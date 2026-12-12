-- Report and KPI queries over the logical model (schemas/logical-model.sql). Stage 2, PRELIMINARY PROPOSAL.
-- Purpose: show that RPT-01 … RPT-03 and KPI-01 … KPI-09 can be computed from the proposed information model.
-- validation/scripts/validate_stage2.py runs every block on a SYNTHETIC dataset and compares the result with
-- hand-calculated values. This proves computability of the model, not the correctness of an implemented system.
--
-- Parameters: :period_start, :period_end — the half-open period [start; end) in MSK (spec §14.1, BR-24).
-- Rules applied everywhere: periods by event time (occurred_at), never by recorded_at (BR-24); cancelled records are
-- excluded (NFR-17); import rows count only from ACCEPTED files and only when INCLUDED (BR-22); durations use only
-- records whose time quality is CONFIRMED (spec §14.1).

-- name: RPT-01
-- "Number of computers assembled per period": distinct products whose primary assembly completed in the period.
WITH ev AS (
  SELECT ar.product_id AS product_ref, wo.production_type
  FROM assembly_record ar JOIN product p ON p.product_id = ar.product_id JOIN work_order wo ON wo.work_order_id = p.work_order_id
  WHERE ar.occurred_at >= :period_start AND ar.occurred_at < :period_end
  UNION ALL
  SELECT r.product_ref, r.production_type
  FROM import_row r JOIN import_batch b ON b.batch_id = r.batch_id
  WHERE b.status = 'ACCEPTED' AND r.event_kind = 'ASSEMBLY' AND r.dedup_status = 'INCLUDED'
    AND r.occurred_at >= :period_start AND r.occurred_at < :period_end
)
SELECT production_type, COUNT(DISTINCT product_ref) AS assembled_computers FROM ev GROUP BY production_type ORDER BY production_type;

-- name: RPT-02
-- "Number of defective computers per period, by assembler": a product with >= 1 negative final-test attempt in the
-- period, once per period, attributed to the assembler of its assembly record (A-11, preliminary until OQ-01).
WITH ev AS (
  SELECT a.product_id AS product_ref, ar.assembler_id AS assembler_ref
  FROM final_test_attempt a JOIN assembly_record ar ON ar.product_id = a.product_id
  WHERE a.result = 'FAILED' AND a.occurred_at >= :period_start AND a.occurred_at < :period_end
    AND NOT EXISTS (SELECT 1 FROM record_cancellation c WHERE c.target_table = 'final_test_attempt' AND c.target_id = a.attempt_id)
  UNION ALL
  SELECT r.product_ref, r.assembler_ref
  FROM import_row r JOIN import_batch b ON b.batch_id = r.batch_id
  WHERE b.status = 'ACCEPTED' AND r.event_kind = 'TEST_ATTEMPT' AND r.result = 'FAILED' AND r.dedup_status = 'INCLUDED'
    AND r.occurred_at >= :period_start AND r.occurred_at < :period_end
)
SELECT assembler_ref, COUNT(DISTINCT product_ref) AS defective_computers, COUNT(*) AS negative_attempts
FROM ev GROUP BY assembler_ref ORDER BY assembler_ref;

-- name: RPT-03
-- "List of the components that fail most often, per period": confirmed defects of both stages, each item once.
WITH ev AS (
  SELECT d.item_id AS item_ref, i.item_type_code, d.stage
  FROM confirmed_defect d JOIN component_item i ON i.item_id = d.item_id
  WHERE d.occurred_at >= :period_start AND d.occurred_at < :period_end
    AND NOT EXISTS (SELECT 1 FROM record_cancellation c WHERE c.target_table = 'confirmed_defect' AND c.target_id = d.defect_id)
  UNION ALL
  SELECT r.item_ref, r.item_type_code, r.stage
  FROM import_row r JOIN import_batch b ON b.batch_id = r.batch_id
  WHERE b.status = 'ACCEPTED' AND r.event_kind = 'DEFECT' AND r.dedup_status = 'INCLUDED'
    AND r.occurred_at >= :period_start AND r.occurred_at < :period_end
)
SELECT item_type_code, stage, COUNT(DISTINCT item_ref) AS confirmed_defects
FROM ev GROUP BY item_type_code, stage ORDER BY confirmed_defects DESC, item_type_code, stage;

-- name: KPI-01
-- Output of assembled computers per period (= main counter of RPT-01).
WITH ev AS (
  SELECT ar.product_id AS product_ref FROM assembly_record ar
  WHERE ar.occurred_at >= :period_start AND ar.occurred_at < :period_end
  UNION ALL
  SELECT r.product_ref FROM import_row r JOIN import_batch b ON b.batch_id = r.batch_id
  WHERE b.status = 'ACCEPTED' AND r.event_kind = 'ASSEMBLY' AND r.dedup_status = 'INCLUDED'
    AND r.occurred_at >= :period_start AND r.occurred_at < :period_end
)
SELECT COUNT(DISTINCT product_ref) AS value FROM ev;

-- name: KPI-02
-- Mean lead time from assembly to handover, hours, over handovers in the period.
SELECT ROUND(AVG((julianday(h.occurred_at) - julianday(ar.occurred_at)) * 24.0), 2) AS value
FROM handover h JOIN assembly_record ar ON ar.product_id = h.product_id
WHERE h.occurred_at >= :period_start AND h.occurred_at < :period_end
  AND h.occurred_at_quality = 'CONFIRMED' AND ar.occurred_at_quality = 'CONFIRMED';

-- name: KPI-03
-- First-pass yield, %: attempt No. 1 performed in the period and passed / all attempts No. 1 in the period.
SELECT ROUND(100.0 * SUM(a.result = 'PASSED') / COUNT(*), 2) AS value
FROM final_test_attempt a
WHERE a.attempt_no = 1 AND a.occurred_at >= :period_start AND a.occurred_at < :period_end
  AND NOT EXISTS (SELECT 1 FROM record_cancellation c WHERE c.target_table = 'final_test_attempt' AND c.target_id = a.attempt_id);

-- name: KPI-04
-- Defect rate at incoming inspection, %: items with a negative result / items inspected in the period.
SELECT ROUND(100.0 * SUM(ii.result = 'FAILED') / COUNT(*), 2) AS value
FROM incoming_inspection ii
WHERE ii.occurred_at >= :period_start AND ii.occurred_at < :period_end;

-- name: KPI-05
-- Failure rate of an item type at final inspection, %: cohort = items of the type installed in the period
-- (assembly or replacement); numerator = cohort items with a confirmed FINAL defect at the calculation date.
SELECT i.item_type_code,
       COUNT(DISTINCT c.item_id) AS installed,
       COUNT(DISTINCT CASE WHEN d.stage = 'FINAL' THEN c.item_id END) AS failed,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN d.stage = 'FINAL' THEN c.item_id END) / COUNT(DISTINCT c.item_id), 2) AS value
FROM product_composition c JOIN component_item i ON i.item_id = c.item_id
LEFT JOIN confirmed_defect d ON d.item_id = c.item_id
     AND NOT EXISTS (SELECT 1 FROM record_cancellation x WHERE x.target_table = 'confirmed_defect' AND x.target_id = d.defect_id)
WHERE c.installed_at >= :period_start AND c.installed_at < :period_end
GROUP BY i.item_type_code ORDER BY i.item_type_code;

-- name: KPI-06
-- Share of assembly errors among the established causes of failures, %.
SELECT ROUND(100.0 * SUM(f.outcome = 'ASSEMBLY_ERROR_CONFIRMED') / COUNT(*), 2) AS value
FROM diagnostic_finding f
WHERE f.outcome IN ('ASSEMBLY_ERROR_CONFIRMED','COMPONENT_DEFECT_CONFIRMED')
  AND f.occurred_at >= :period_start AND f.occurred_at < :period_end
  AND NOT EXISTS (SELECT 1 FROM record_cancellation c WHERE c.target_table = 'diagnostic_finding' AND c.target_id = f.finding_id);

-- name: KPI-07
-- Mean diagnosis time, hours: from a negative attempt to the first finding with an established cause on that attempt;
-- episodes completed (first established finding) in the period. Suspension time is included (spec KPI-07).
WITH ep AS (
  SELECT a.attempt_id, a.occurred_at AS started_at,
         (SELECT MIN(f.occurred_at) FROM diagnostic_finding f
          WHERE f.attempt_id = a.attempt_id AND f.outcome IN ('COMPONENT_DEFECT_CONFIRMED','ASSEMBLY_ERROR_CONFIRMED')
            AND f.occurred_at_quality = 'CONFIRMED') AS ended_at
  FROM final_test_attempt a
  WHERE a.result = 'FAILED' AND a.occurred_at_quality = 'CONFIRMED'
)
SELECT ROUND(AVG((julianday(ended_at) - julianday(started_at)) * 24.0), 2) AS value
FROM ep WHERE ended_at >= :period_start AND ended_at < :period_end;

-- name: KPI-08
-- Mean time from handover to the warranty card, hours, over cards issued in the period.
SELECT ROUND(AVG((julianday(w.occurred_at) - julianday(h.occurred_at)) * 24.0), 2) AS value
FROM warranty_card w JOIN handover h ON h.product_id = w.product_id
WHERE w.occurred_at >= :period_start AND w.occurred_at < :period_end
  AND w.occurred_at_quality = 'CONFIRMED' AND h.occurred_at_quality = 'CONFIRMED';

-- name: KPI-09
-- Mean waiting time for a replacement item, hours: request -> receipt of an item that passed BR-08, receipts in the period.
-- A rejected item (BR-08) does not end the wait.
SELECT ROUND(AVG((julianday(k.occurred_at) - julianday(r.requested_at)) * 24.0), 2) AS value
FROM replacement r JOIN replacement_receipt_check k ON k.check_id = r.accepted_check_id
WHERE k.result = 'ACCEPTED' AND k.occurred_at >= :period_start AND k.occurred_at < :period_end;

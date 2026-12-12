-- SYNTHETIC DATA — invented for the structural check of the Stage 2 logical model (TASK 07). Not workshop data.
-- Period under test: November 2026 = [2026-11-01T00:00:00+03:00; 2026-12-01T00:00:00+03:00).
-- Story: WO-1 (PT-01, retail, N = 1) and WO-2 (PT-02, wholesale, N = 2). P-2 fails its first final test; the AI
-- recommends the SSD; the inspector checks it physically and confirms the defect; the SSD is replaced by an allowed
-- substitute and P-2 passes the repeat test. P-3 is assembled at 23:59 on 30 November and registered on 1 December.
-- One incoming-inspection defect (I-13) has no product. A historical spreadsheet adds three rows and one duplicate.

INSERT INTO department VALUES
 ('WORKSHOP','Assembly workshop','WORKSHOP',0), ('MANAGEMENT','Workshop management','MANAGEMENT',0),
 ('WAREHOUSE','Warehouse','ADJACENT',0), ('REJECTS','Rejects (warranty service) department','ADJACENT',0),
 ('RETAIL_SALES','Retail sales department','ADJACENT',1), ('WHOLESALE_DEALER','Wholesale and dealer department','ADJACENT',1);
INSERT INTO role VALUES ('ASSEMBLER','Assembler'),('INSPECTOR','Inspector-tester'),('FOREMAN','Workshop foreman'),('ADMIN','Administrator'),('MANAGEMENT','Management');
INSERT INTO role_permission VALUES ('INSPECTOR','REGISTER_TEST_ATTEMPT'),('INSPECTOR','REQUEST_RECOMMENDATION'),('INSPECTOR','DECIDE_RECOMMENDATION'),
 ('INSPECTOR','REGISTER_FINDING'),('INSPECTOR','CONFIRM_DEFECT'),('FOREMAN','CONFIRM_DEFECT'),('FOREMAN','REQUEST_REPLACEMENT'),('FOREMAN','ASSIGN_SERIAL');
INSERT INTO app_user VALUES
 ('U-ASM-1','asm1','Assembler A (synthetic)','ASSEMBLER','WORKSHOP','ACTIVE'), ('U-ASM-2','asm2','Assembler B (synthetic)','ASSEMBLER','WORKSHOP','ACTIVE'),
 ('U-INS-1','ins1','Inspector C (synthetic)','INSPECTOR','WORKSHOP','ACTIVE'), ('U-FOR-1','for1','Foreman D (synthetic)','FOREMAN','WORKSHOP','ACTIVE'),
 ('U-ADM-1','adm1','Administrator E (synthetic)','ADMIN','WORKSHOP','ACTIVE');
INSERT INTO item_type VALUES
 ('MB-A','Motherboard A','BOARD','VendorX','VX-MB-A',1,'ACTIVE',1), ('CPU-X','Processor X','CPU','VendorX','VX-CPU-X',1,'ACTIVE',1),
 ('RAM-16','Memory module 16 GB','MEMORY','VendorY','VY-RAM16',1,'ACTIVE',1), ('SSD-1T','SSD 1 TB NVMe M.2','STORAGE','VendorX','VX-NV1T',1,'ACTIVE',2),
 ('SSD-1T-B','SSD 1 TB NVMe M.2, analogue B','STORAGE','VendorZ','VZ-1TB-M2',1,'ACTIVE',1);
INSERT INTO computer_model VALUES ('MDL-OFFICE','Office computer (synthetic)','ACTIVE');
INSERT INTO bom_version VALUES ('BOM-OFFICE-1','MDL-OFFICE',1,'APPROVED','U-ADM-1','2026-10-01T09:00:00+03:00');
INSERT INTO bom_line VALUES ('BOM-OFFICE-1',1,'MB-A',1),('BOM-OFFICE-1',2,'CPU-X',1),('BOM-OFFICE-1',3,'RAM-16',1),('BOM-OFFICE-1',4,'SSD-1T',1);
INSERT INTO bom_substitute VALUES ('BOM-OFFICE-1',4,'SSD-1T-B');
INSERT INTO test_result_code VALUES ('E-BOOT-01','POST and boot','No boot from the system drive','ACTIVE'),('E-MEM-02','Memory test','Memory errors','ACTIVE');
INSERT INTO system_parameter VALUES ('AI_ENABLED','1',NULL,'AI-01 (switch)','U-ADM-1','2026-11-01T08:00:00+03:00'),
 ('AI_TIMEOUT_S','15','s','NFR-11 (engineering target, requires validation)','U-ADM-1','2026-11-01T08:00:00+03:00'),
 ('AI_MAX_TOOL_CALLS','4',NULL,'Harness bound (D-84; engineering target, requires validation)','U-ADM-1','2026-11-01T08:00:00+03:00');

INSERT INTO work_order VALUES
 ('WO-1','ORD-0001','PT-01','RETAIL_SALES','RETAIL_SALES',1,NULL,'CHECKED','U-FOR-1','2026-11-02T08:00:00+03:00','CONFIRMED','2026-11-02T08:05:00+03:00'),
 ('WO-2','JOB-0002','PT-02','MANAGEMENT','WHOLESALE_DEALER',2,'BOM-OFFICE-1','CHECKED','U-FOR-1','2026-11-02T08:10:00+03:00','CONFIRMED','2026-11-02T08:12:00+03:00');
INSERT INTO product VALUES ('P-1','WO-1',1,'CREATED',NULL,NULL,NULL,0),('P-2','WO-2',1,'CREATED',NULL,NULL,NULL,0),('P-3','WO-2',2,'CREATED',NULL,NULL,NULL,0);
INSERT INTO order_config_line VALUES ('WO-1',1,'MB-A',1,NULL),('WO-1',2,'CPU-X',1,NULL),('WO-1',3,'RAM-16',1,NULL),('WO-1',4,'SSD-1T',1,NULL);

INSERT INTO transfer_note VALUES
 ('TN-1','DOC02-0001','WO-1','U-FOR-1','2026-11-02T09:00:00+03:00','CONFIRMED','2026-11-02T09:10:00+03:00'),
 ('TN-2','DOC02-0002','WO-2','U-FOR-1','2026-11-02T09:30:00+03:00','CONFIRMED','2026-11-02T09:40:00+03:00'),
 ('TN-3','DOC02-0003',NULL,'U-FOR-1','2026-11-12T08:30:00+03:00','CONFIRMED','2026-11-12T08:35:00+03:00');
INSERT INTO transfer_note_line VALUES ('TN-1',1,'MB-A',1),('TN-1',2,'CPU-X',1),('TN-1',3,'RAM-16',1),('TN-1',4,'SSD-1T',1),
 ('TN-2',1,'MB-A',2),('TN-2',2,'CPU-X',2),('TN-2',3,'RAM-16',3),('TN-2',4,'SSD-1T',2),('TN-3',1,'SSD-1T-B',1);
INSERT INTO component_item VALUES
 ('I-01','MB-A','MBA-1001','TN-1','RECEIVED',NULL),('I-02','CPU-X','CPX-2001','TN-1','RECEIVED',NULL),('I-03','RAM-16','R16-3001','TN-1','RECEIVED',NULL),('I-04','SSD-1T','S1T-4001','TN-1','RECEIVED',NULL),
 ('I-05','MB-A','MBA-1002','TN-2','RECEIVED',NULL),('I-06','CPU-X','CPX-2002','TN-2','RECEIVED',NULL),('I-07','RAM-16','R16-3002','TN-2','RECEIVED',NULL),('I-08','SSD-1T','S1T-4002','TN-2','RECEIVED',NULL),
 ('I-09','MB-A','MBA-1003','TN-2','RECEIVED',NULL),('I-10','CPU-X','CPX-2003','TN-2','RECEIVED',NULL),('I-11','RAM-16','R16-3003','TN-2','RECEIVED',NULL),('I-12','SSD-1T','S1T-4003','TN-2','RECEIVED',NULL),
 ('I-13','RAM-16','R16-3004','TN-2','RECEIVED',NULL),('I-14','SSD-1T-B',NULL,'TN-3','RECEIVED',NULL);

-- Incoming inspection: 14 items, 1 failed (I-13) -> incoming defect without a product, transferred to the rejects department.
INSERT INTO incoming_inspection VALUES
 ('II-01','I-01','PASSED',NULL,'U-INS-1','2026-11-02T11:00:00+03:00','CONFIRMED','2026-11-02T11:01:00+03:00'),
 ('II-02','I-02','PASSED',NULL,'U-INS-1','2026-11-02T11:02:00+03:00','CONFIRMED','2026-11-02T11:03:00+03:00'),
 ('II-03','I-03','PASSED',NULL,'U-INS-1','2026-11-02T11:04:00+03:00','CONFIRMED','2026-11-02T11:05:00+03:00'),
 ('II-04','I-04','PASSED',NULL,'U-INS-1','2026-11-02T11:06:00+03:00','CONFIRMED','2026-11-02T11:07:00+03:00'),
 ('II-05','I-05','PASSED',NULL,'U-INS-1','2026-11-02T11:08:00+03:00','CONFIRMED','2026-11-02T11:09:00+03:00'),
 ('II-06','I-06','PASSED',NULL,'U-INS-1','2026-11-02T11:10:00+03:00','CONFIRMED','2026-11-02T11:11:00+03:00'),
 ('II-07','I-07','PASSED',NULL,'U-INS-1','2026-11-02T11:12:00+03:00','CONFIRMED','2026-11-02T11:13:00+03:00'),
 ('II-08','I-08','PASSED',NULL,'U-INS-1','2026-11-02T11:14:00+03:00','CONFIRMED','2026-11-02T11:15:00+03:00'),
 ('II-09','I-09','PASSED',NULL,'U-INS-1','2026-11-02T11:16:00+03:00','CONFIRMED','2026-11-02T11:17:00+03:00'),
 ('II-10','I-10','PASSED',NULL,'U-INS-1','2026-11-02T11:18:00+03:00','CONFIRMED','2026-11-02T11:19:00+03:00'),
 ('II-11','I-11','PASSED',NULL,'U-INS-1','2026-11-02T11:20:00+03:00','CONFIRMED','2026-11-02T11:21:00+03:00'),
 ('II-12','I-12','PASSED',NULL,'U-INS-1','2026-11-02T11:22:00+03:00','CONFIRMED','2026-11-02T11:23:00+03:00'),
 ('II-13','I-13','FAILED','Memory test errors at slot 1','U-INS-1','2026-11-02T11:24:00+03:00','CONFIRMED','2026-11-02T11:25:00+03:00'),
 ('II-14','I-14','PASSED',NULL,'U-INS-1','2026-11-12T08:50:00+03:00','CONFIRMED','2026-11-12T08:51:00+03:00');
UPDATE component_item SET status = 'INSPECTION_PASSED' WHERE item_id <> 'I-13';
UPDATE component_item SET status = 'DEFECTIVE_INCOMING' WHERE item_id = 'I-13';
INSERT INTO confirmed_defect VALUES ('D-1','I-13','INCOMING','U-INS-1',NULL,NULL,NULL,'II-13','TN-2','WO-2','2026-11-02T11:30:00+03:00','CONFIRMED','2026-11-02T11:31:00+03:00',NULL);
INSERT INTO rejects_transfer VALUES ('RT-1','I-13','D-1','U-FOR-1','2026-11-03T10:00:00+03:00','CONFIRMED','2026-11-03T10:05:00+03:00');
UPDATE component_item SET status = 'TRANSFERRED_TO_REJECTS' WHERE item_id = 'I-13';

-- Primary assembly (P-3 completed 30 Nov 23:59, registered 1 Dec 08:10: counted in November, BR-24).
INSERT INTO assembly_record VALUES
 ('AR-1','P-1','U-ASM-1','2026-11-05T10:00:00+03:00','CONFIRMED','2026-11-05T10:05:00+03:00'),
 ('AR-2','P-2','U-ASM-2','2026-11-06T10:00:00+03:00','CONFIRMED','2026-11-06T10:05:00+03:00'),
 ('AR-3','P-3','U-ASM-2','2026-11-30T23:59:00+03:00','CONFIRMED','2026-12-01T08:10:00+03:00');
UPDATE component_item SET status = 'INSTALLED', assigned_product_id = 'P-1' WHERE item_id IN ('I-01','I-02','I-03','I-04');
UPDATE component_item SET status = 'INSTALLED', assigned_product_id = 'P-2' WHERE item_id IN ('I-05','I-06','I-07','I-08');
UPDATE component_item SET status = 'INSTALLED', assigned_product_id = 'P-3' WHERE item_id IN ('I-09','I-10','I-11','I-12');
INSERT INTO product_composition VALUES
 ('C-01','P-1','I-01','ASSEMBLY','AR-1',NULL,'2026-11-05T10:00:00+03:00',NULL,NULL), ('C-02','P-1','I-02','ASSEMBLY','AR-1',NULL,'2026-11-05T10:00:00+03:00',NULL,NULL),
 ('C-03','P-1','I-03','ASSEMBLY','AR-1',NULL,'2026-11-05T10:00:00+03:00',NULL,NULL), ('C-04','P-1','I-04','ASSEMBLY','AR-1',NULL,'2026-11-05T10:00:00+03:00',NULL,NULL),
 ('C-05','P-2','I-05','ASSEMBLY','AR-2',NULL,'2026-11-06T10:00:00+03:00',NULL,NULL), ('C-06','P-2','I-06','ASSEMBLY','AR-2',NULL,'2026-11-06T10:00:00+03:00',NULL,NULL),
 ('C-07','P-2','I-07','ASSEMBLY','AR-2',NULL,'2026-11-06T10:00:00+03:00',NULL,NULL), ('C-08','P-2','I-08','ASSEMBLY','AR-2',NULL,'2026-11-06T10:00:00+03:00',NULL,NULL),
 ('C-09','P-3','I-09','ASSEMBLY','AR-3',NULL,'2026-11-30T23:59:00+03:00',NULL,NULL), ('C-10','P-3','I-10','ASSEMBLY','AR-3',NULL,'2026-11-30T23:59:00+03:00',NULL,NULL),
 ('C-11','P-3','I-11','ASSEMBLY','AR-3',NULL,'2026-11-30T23:59:00+03:00',NULL,NULL), ('C-12','P-3','I-12','ASSEMBLY','AR-3',NULL,'2026-11-30T23:59:00+03:00',NULL,NULL);
UPDATE product SET status = 'ASSEMBLED';

-- P-1 passes. P-2 fails (E-BOOT-01) and goes to diagnosis.
INSERT INTO final_test_attempt VALUES
 ('A-1-1','P-1',1,'PASSED','POST and boot',NULL,NULL,NULL,'U-INS-1',NULL,'2026-11-05T15:00:00+03:00','CONFIRMED','2026-11-05T15:02:00+03:00',NULL),
 ('A-2-1','P-2',1,'FAILED','POST and boot','E-BOOT-01','No boot; drive not listed','Bench 2: the drive is not visible in the firmware setup.','U-INS-1',NULL,'2026-11-06T15:00:00+03:00','CONFIRMED','2026-11-06T15:03:00+03:00',NULL);
UPDATE product SET status = 'TEST_PASSED' WHERE product_id = 'P-1';
UPDATE product SET status = 'UNDER_DIAGNOSIS' WHERE product_id = 'P-2';

-- AI recommendation (valid): rank 1 = I-08 (SSD), rank 2 = I-07 (RAM). The note above is an ordinary one; the AI never
-- received it (D-121), and a note that looked like a command would have stopped the AI request (D-122).
-- context_snapshot = schemas/examples/diagnostic-context.valid.json in canonical form (sorted keys, no spaces); context_sha256 is its
-- SHA-256, checked by validate_stage2.py (REV-S2-07). case_version = the product's diagnostic case version at request time (REV-S2-05).
INSERT INTO diagnostic_recommendation VALUES ('REC-1','P-2','A-2-1','AI','V',1,'PASS V1-V9','provider-model','synthetic-1','diag-prompt-0.1','1.1','a3705ddf3aaa3c5995e7be5fa62a6480f9f8bb4cbdf5b816619f5862d87d4a5a','{"status":"CANDIDATES"}','U-INS-1','2026-11-06T16:00:00+03:00','2026-11-06T16:00:07+03:00',(SELECT diag_version FROM product WHERE product_id = 'P-2'),'{"components":[{"category_code":"BOARD","installed_at":"2026-11-06T10:00:00+03:00","item_id":"I-05","item_type_code":"MB-A","item_type_name":"Motherboard A","source":"ASSEMBLY"},{"category_code":"CPU","installed_at":"2026-11-06T10:00:00+03:00","item_id":"I-06","item_type_code":"CPU-X","item_type_name":"Processor X","source":"ASSEMBLY"},{"category_code":"MEMORY","installed_at":"2026-11-06T10:00:00+03:00","item_id":"I-07","item_type_code":"RAM-16","item_type_name":"Memory module 16 GB","source":"ASSEMBLY"},{"category_code":"STORAGE","installed_at":"2026-11-06T10:00:00+03:00","item_id":"I-08","item_type_code":"SSD-1T","item_type_name":"SSD 1 TB NVMe M.2","source":"ASSEMBLY"}],"contract_version":"1.1","data_quality":{"complete":true,"missing":[],"source_max_age_s":2},"failure_statistics":{"basis":"CONFIRMED_FINAL_DEFECTS","result_code":"E-BOOT-01","rows":[{"confirmed_defects":7,"item_type_code":"SSD-1T"},{"confirmed_defects":3,"item_type_code":"MB-A"},{"confirmed_defects":1,"item_type_code":"RAM-16"},{"confirmed_defects":0,"item_type_code":"CPU-X"}],"window_end":"2026-11-01T00:00:00+03:00","window_start":"2026-01-01T00:00:00+03:00"},"generated_at":"2026-11-06T16:00:02+03:00","product":{"model_code":"MDL-OFFICE","product_id":"P-2","production_type":"PT-02","status":"UNDER_DIAGNOSIS"},"request_id":"REC-1","test_attempt":{"attempt_id":"A-2-1","attempt_no":1,"occurred_at":"2026-11-06T15:00:00+03:00","result":"FAILED","result_code":"E-BOOT-01","result_code_description":"No boot from the system drive","test_step":"POST and boot"},"withheld_free_text":["inspector_note","symptom"]}','REC-1');
INSERT INTO recommendation_candidate VALUES ('REC-1',1,'I-08','HIGH',NULL),('REC-1',2,'I-07','LOW',NULL);
INSERT INTO candidate_evidence VALUES ('REC-1',1,1,'TEST_ATTEMPT','A-2-1'),('REC-1',1,2,'FAILURE_STATS','SSD-1T'),('REC-1',2,1,'COMPONENT','I-07');
-- FALLBACK record of the same request REC-1 (FR-22, D-101): always stored; ranks the item types of the composition by confirmed
-- FINAL defects for E-BOOT-01 in the snapshot (SSD-1T 7, MB-A 3, RAM-16 1; CPU-X 0 is not listed). Same snapshot and hash.
INSERT INTO diagnostic_recommendation SELECT 'REC-1-FB', product_id, attempt_id, 'FALLBACK', 'V', 1, 'FR-22 ranking of confirmed FINAL defects', NULL, NULL, NULL, contract_version, context_sha256, NULL, requested_by, requested_at, requested_at, case_version, context_snapshot, diag_request_id FROM diagnostic_recommendation WHERE recommendation_id = 'REC-1';
INSERT INTO recommendation_candidate VALUES ('REC-1-FB',1,'I-08',NULL,7),('REC-1-FB',2,'I-05',NULL,3),('REC-1-FB',3,'I-07',NULL,1);
INSERT INTO tool_call_log VALUES
 ('TC-1','REC-1',1,'get_test_result',1,'{"product_id":"P-2","attempt_id":"A-2-1"}','OK','h1',NULL,'2026-11-06T16:00:01+03:00',40),
 ('TC-2','REC-1',2,'get_product_components',1,'{"product_id":"P-2"}','OK','h2',NULL,'2026-11-06T16:00:01+03:00',35),
 ('TC-3','REC-1',3,'get_component_failure_statistics',1,'{"item_type_codes":["MB-A","CPU-X","RAM-16","SSD-1T"],"result_code":"E-BOOT-01"}','OK','h3',NULL,'2026-11-06T16:00:02+03:00',52),
 ('TC-4','REC-1',4,'run_sql',0,'{"query":"UPDATE product ..."}','DENIED',NULL,'TOOL_NOT_ALLOWED','2026-11-06T16:00:03+03:00',1);
INSERT INTO recommendation_decision VALUES ('DEC-1','REC-1','ACCEPT_FOR_CHECK',1,'Check the SSD first','U-INS-1','2026-11-06T16:05:00+03:00');

-- Physical check, human finding with evidence, confirmed final-inspection defect.
INSERT INTO diagnostic_finding VALUES ('F-1','P-2','A-2-1','I-08',NULL,'COMPONENT_DEFECT_CONFIRMED','Drive not detected in BIOS; not detected on the reference bench either','U-INS-1','REC-1','2026-11-07T10:00:00+03:00','CONFIRMED','2026-11-07T10:02:00+03:00',NULL);
INSERT INTO confirmed_defect VALUES ('D-2','I-08','FINAL','U-INS-1','P-2','A-2-1','F-1',NULL,NULL,NULL,'2026-11-07T10:05:00+03:00','CONFIRMED','2026-11-07T10:06:00+03:00',NULL);

-- Replacement: request, a receipt check that accepts the allowed substitute I-14, installation.
INSERT INTO replacement VALUES ('R-1','D-2','P-2','SSD-1T','U-FOR-1','2026-11-07T11:00:00+03:00','REQUESTED',NULL,NULL,NULL,NULL,NULL,'2026-11-07T11:01:00+03:00');
UPDATE product SET status = 'AWAITING_REPLACEMENT' WHERE product_id = 'P-2';
INSERT INTO warehouse_notification VALUES ('N-1','REPLACEMENT_REQUEST',NULL,'R-1','2026-11-07T11:01:00+03:00','DELIVERED');
INSERT INTO replacement_receipt_check VALUES ('K-1','R-1','I-14','TN-3',1,1,1,1,'ACCEPTED','U-FOR-1','2026-11-12T09:00:00+03:00','2026-11-12T09:01:00+03:00');
UPDATE replacement SET status = 'RECEIVED', accepted_check_id = 'K-1' WHERE replacement_id = 'R-1';
UPDATE component_item SET status = 'RESERVED_FOR_REPLACEMENT', assigned_product_id = 'P-2' WHERE item_id = 'I-14';
UPDATE replacement SET status = 'INSTALLED', removed_item_id = 'I-08', installed_item_id = 'I-14', installed_by = 'U-ASM-2', installed_at = '2026-11-12T10:00:00+03:00' WHERE replacement_id = 'R-1';
UPDATE product_composition SET removed_at = '2026-11-12T10:00:00+03:00', removal_replacement_id = 'R-1' WHERE composition_id = 'C-08';
UPDATE component_item SET status = 'REMOVED_FAULTY', assigned_product_id = NULL WHERE item_id = 'I-08';
INSERT INTO product_composition VALUES ('C-13','P-2','I-14','REPLACEMENT',NULL,'R-1','2026-11-12T10:00:00+03:00',NULL,NULL);
UPDATE component_item SET status = 'INSTALLED' WHERE item_id = 'I-14';
INSERT INTO rejects_transfer VALUES ('RT-2','I-08','D-2','U-FOR-1','2026-11-12T11:00:00+03:00','CONFIRMED','2026-11-12T11:02:00+03:00');
UPDATE component_item SET status = 'TRANSFERRED_TO_REJECTS' WHERE item_id = 'I-08';
INSERT INTO retest_justification VALUES ('J-1','P-2','REPLACEMENT_INSTALLED','F-1','R-1',NULL,'SSD replaced by the allowed substitute SSD-1T-B','U-FOR-1','2026-11-12T10:05:00+03:00','CONFIRMED','2026-11-12T10:06:00+03:00');
UPDATE product SET status = 'AWAITING_RETEST' WHERE product_id = 'P-2';
INSERT INTO final_test_attempt VALUES ('A-2-2','P-2',2,'PASSED','POST and boot',NULL,NULL,NULL,'U-INS-1','J-1','2026-11-12T14:00:00+03:00','CONFIRMED','2026-11-12T14:02:00+03:00',NULL);
UPDATE product SET status = 'TEST_PASSED' WHERE product_id = 'P-2';

-- P-3: first test on 1 December (outside the November period).
INSERT INTO final_test_attempt VALUES ('A-3-1','P-3',1,'PASSED','POST and boot',NULL,NULL,NULL,'U-INS-1',NULL,'2026-12-01T10:00:00+03:00','CONFIRMED','2026-12-01T10:02:00+03:00',NULL);
UPDATE product SET status = 'TEST_PASSED' WHERE product_id = 'P-3';

-- Serial numbers, handovers, warranty cards, completion.
UPDATE product SET serial_number = 'SN-0001', serial_assigned_at = '2026-11-05T16:00:00+03:00', serial_assigned_by = 'U-FOR-1', status = 'SERIAL_ASSIGNED' WHERE product_id = 'P-1';
UPDATE product SET serial_number = 'SN-0002', serial_assigned_at = '2026-11-12T15:00:00+03:00', serial_assigned_by = 'U-FOR-1', status = 'SERIAL_ASSIGNED' WHERE product_id = 'P-2';
INSERT INTO handover VALUES ('H-1','P-1','RETAIL_SALES','Retail manager (synthetic)','U-FOR-1','2026-11-06T09:00:00+03:00','CONFIRMED','2026-11-06T09:05:00+03:00'),
 ('H-2','P-2','WHOLESALE_DEALER','Wholesale manager (synthetic)','U-FOR-1','2026-11-13T09:00:00+03:00','CONFIRMED','2026-11-13T09:05:00+03:00');
UPDATE product SET status = 'HANDED_OVER' WHERE product_id IN ('P-1','P-2');
INSERT INTO warranty_card VALUES ('W-1','WC-0001','P-1','SN-0001','U-FOR-1','2026-11-06T12:00:00+03:00','CONFIRMED','2026-11-06T12:01:00+03:00'),
 ('W-2','WC-0002','P-2','SN-0002','U-FOR-1','2026-11-14T09:00:00+03:00','CONFIRMED','2026-11-14T09:01:00+03:00');
UPDATE product SET status = 'COMPLETED' WHERE product_id IN ('P-1','P-2');
UPDATE work_order SET status = 'FULFILLED' WHERE work_order_id = 'WO-1';

-- Historical spreadsheet loaded on 2 December: row 1 duplicates the system assembly of P-1 and is excluded (BR-22).
INSERT INTO import_batch VALUES ('B-1','history-2026-11.xlsx','synthetic-sha256','HIST-EVENTS',1,'ACCEPTED',0,NULL,'U-FOR-1','2026-12-02T09:00:00+03:00');
INSERT INTO import_row VALUES
 ('B-1',1,'ASSEMBLY','ASSEMBLY:P-1','P-1','PT-01','U-ASM-1',NULL,NULL,NULL,NULL,NULL,'2026-11-05T00:00:00+03:00','INCOMPLETE','EXCLUDED_DUPLICATE','assembly_record:AR-1'),
 ('B-1',2,'ASSEMBLY','ASSEMBLY:HIST-0007','HIST-0007','PT-01','U-ASM-1',NULL,NULL,NULL,NULL,NULL,'2026-11-20T00:00:00+03:00','INCOMPLETE','INCLUDED',NULL),
 ('B-1',3,'TEST_ATTEMPT','TEST:HIST-0007:1','HIST-0007',NULL,'U-ASM-1',1,'FAILED',NULL,NULL,NULL,'2026-11-21T00:00:00+03:00','INCOMPLETE','INCLUDED',NULL),
 ('B-1',4,'DEFECT','DEFECT:HIST-ITEM-3:FINAL',NULL,NULL,NULL,NULL,NULL,'HIST-ITEM-3','RAM-16','FINAL','2026-11-21T00:00:00+03:00','INCOMPLETE','INCLUDED',NULL);

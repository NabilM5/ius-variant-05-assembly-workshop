"""SYNTHETIC demo seed (D-105). Invented data for demonstrating the prototype; not workshop data, not a measurement.

Loaded after validation/stage2/synthetic-dataset.sql. Adds:
* WO-3 (PT-02, wholesale, N = 3): products P-4, P-5, P-6 assembled on 2026-12-08 and waiting for the final test;
* WO-H (PT-02, N = 5): five historical products of October 2026 that failed E-BOOT-01 and got a confirmed FINAL defect
  after a human finding (SSD-1T × 3, MB-A × 1, RAM-16 × 1), so that the statistics tool and the fallback ranking have
  something to rank. Their replacement is outside the prototype; the seed leaves them «Ожидает замены комплектующего».
Every row passes the triggers of schemas/logical-model.sql (the seed uses the same database rules as the application)."""

TYPES = ["MB-A", "CPU-X", "RAM-16", "SSD-1T"]
SERIAL = {"MB-A": "MBA", "CPU-X": "CPX", "RAM-16": "R16", "SSD-1T": "S1T"}


def _items(con, note_id, start, products, assembled_at, ar_prefix, assembler):
    """Create 4 items per product, inspect them, assemble the product. Returns {product_id: {type: item_id}}."""
    out, n = {}, start
    for k, pid in enumerate(products):
        out[pid] = {}
        ar = f"{ar_prefix}{pid.split('-', 1)[1]}"
        con.execute("INSERT INTO assembly_record VALUES (?,?,?,?, 'CONFIRMED', ?)", (ar, pid, assembler[k % 2], assembled_at, assembled_at))
        for t in TYPES:
            iid = f"I-{n:02d}"
            con.execute("INSERT INTO component_item VALUES (?,?,?,?, 'INSPECTION_PASSED', NULL)", (iid, t, f"{SERIAL[t]}-{5000 + n}", note_id))
            con.execute("INSERT INTO incoming_inspection VALUES (?,?, 'PASSED', NULL, 'U-INS-1', ?, 'CONFIRMED', ?)",
                        (f"II-{n:02d}", iid, assembled_at[:11] + "08:00:00+03:00", assembled_at[:11] + "08:01:00+03:00"))
            con.execute("UPDATE component_item SET status = 'INSTALLED', assigned_product_id = ? WHERE item_id = ?", (pid, iid))
            con.execute("INSERT INTO product_composition VALUES (?,?,?, 'ASSEMBLY', ?, NULL, ?, NULL, NULL)", (f"C-{n:02d}", pid, iid, ar, assembled_at))
            out[pid][t] = iid
            n += 1
        con.execute("UPDATE product SET status = 'ASSEMBLED' WHERE product_id = ?", (pid,))
    return out


def load(con):
    con.execute("PRAGMA foreign_keys = ON")
    # ---- history: WO-H, five products with confirmed FINAL defects for E-BOOT-01 (October 2026)
    con.execute("INSERT INTO work_order VALUES ('WO-H','JOB-0090','PT-02','MANAGEMENT','WHOLESALE_DEALER',5,'BOM-OFFICE-1','CHECKED','U-FOR-1',"
                "'2026-10-05T08:00:00+03:00','CONFIRMED','2026-10-05T08:05:00+03:00')")
    hist = [f"P-H{i}" for i in range(1, 6)]
    for i, pid in enumerate(hist, 1):
        con.execute("INSERT INTO product VALUES (?, 'WO-H', ?, 'CREATED', NULL, NULL, NULL, 0)", (pid, i))
    con.execute("INSERT INTO transfer_note VALUES ('TN-H','DOC02-0090','WO-H','U-FOR-1','2026-10-05T09:00:00+03:00','CONFIRMED','2026-10-05T09:10:00+03:00')")
    con.executemany("INSERT INTO transfer_note_line VALUES ('TN-H',?,?,5)", [(k + 1, t) for k, t in enumerate(TYPES)])
    items = _items(con, "TN-H", 41, hist, "2026-10-06T10:00:00+03:00", "AR-", ("U-ASM-1", "U-ASM-2"))
    faulty = {"P-H1": "SSD-1T", "P-H2": "SSD-1T", "P-H3": "SSD-1T", "P-H4": "MB-A", "P-H5": "RAM-16"}
    for k, pid in enumerate(hist, 1):
        day = f"2026-10-{6 + k:02d}"
        aid, fid, did = f"A-H{k}-1", f"F-H{k}", f"D-H{k}"
        item = items[pid][faulty[pid]]
        con.execute("INSERT INTO final_test_attempt VALUES (?,?,1,'FAILED','POST and boot','E-BOOT-01','No boot',NULL,'U-INS-1',NULL,?, 'CONFIRMED', ?, NULL)",
                    (aid, pid, f"{day}T11:00:00+03:00", f"{day}T11:02:00+03:00"))
        con.execute("UPDATE product SET status = 'UNDER_DIAGNOSIS' WHERE product_id = ?", (pid,))
        con.execute("INSERT INTO diagnostic_finding VALUES (?,?,?,?,NULL,'COMPONENT_DEFECT_CONFIRMED',?, 'U-INS-1', NULL, ?, 'CONFIRMED', ?, NULL)",
                    (fid, pid, aid, item, f"Synthetic history: {faulty[pid]} failed on the reference bench",
                     f"{day}T14:00:00+03:00", f"{day}T14:02:00+03:00"))
        con.execute("INSERT INTO confirmed_defect VALUES (?,?, 'FINAL', 'U-INS-1', ?, ?, ?, NULL, NULL, NULL, ?, 'CONFIRMED', ?, NULL)",
                    (did, item, pid, aid, fid, f"{day}T14:10:00+03:00", f"{day}T14:11:00+03:00"))
        # Replacement request (FR-12) is outside the prototype: the synthetic history ends at «Ожидает замены комплектующего».
        con.execute("UPDATE product SET status = 'AWAITING_REPLACEMENT' WHERE product_id = ?", (pid,))
    # ---- demo order: WO-3, three products assembled and waiting for the final test
    con.execute("INSERT INTO work_order VALUES ('WO-3','JOB-0003','PT-02','MANAGEMENT','WHOLESALE_DEALER',3,'BOM-OFFICE-1','CHECKED','U-FOR-1',"
                "'2026-12-07T08:00:00+03:00','CONFIRMED','2026-12-07T08:05:00+03:00')")
    demo = ["P-4", "P-5", "P-6"]
    for i, pid in enumerate(demo, 1):
        con.execute("INSERT INTO product VALUES (?, 'WO-3', ?, 'CREATED', NULL, NULL, NULL, 0)", (pid, i))
    con.execute("INSERT INTO transfer_note VALUES ('TN-4','DOC02-0004','WO-3','U-FOR-1','2026-12-07T09:00:00+03:00','CONFIRMED','2026-12-07T09:10:00+03:00')")
    con.executemany("INSERT INTO transfer_note_line VALUES ('TN-4',?,?,3)", [(k + 1, t) for k, t in enumerate(TYPES)])
    _items(con, "TN-4", 21, demo, "2026-12-08T10:00:00+03:00", "AR-", ("U-ASM-1", "U-ASM-2"))

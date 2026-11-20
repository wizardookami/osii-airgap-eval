Duplicate upload test, 2026-11-20 18:14 UTC (scanned-bill-of-rights.pdf, 566,685 bytes, sha256 d94f0b04…)
- POST /api/uploads twice: both accepted, no warning; saved as a58fc2e320ab-… and 824ec5218e14-… next to the existing 4e5b33f2c9ed-… copy (3 identical copies on disk).
- Intake run on each copy: "Skipped extraction …; a primary extraction already exists." Item time 0.01 s. Catalog row unchanged (still points at 4e5b33f2c9ed-…, extractor tika). Folder/collection synthesis and embeddings steps still ran.
- Catalog: 1 document per content hash (file_id = sha256). Uploads folder: 50 files for 38 documents (before test: 48 files; textbooks 22 copies of 10 books, 335 MB).
- Browse > uploads shows 36 files, one per hash, under the prefixed stored name. Sort "Name (A–Z)" orders by the random 12-hex prefix, not the title.
- Which copy the catalog shows depends on which copy was last extracted (Peck: catalog shows b4b3eb62333f-…, Nov 20 reprocess run used 4b766e4a261f-…).

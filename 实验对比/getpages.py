# -*- coding: utf-8 -*-
import sys
import os
sys.path.insert(0, r"D:\AAA_Courses\mineru_deps")
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import pypdfium2 as pdfium
for p in sys.argv[1:]:
    doc = pdfium.PdfDocument(p)
    print(p, "pages=", len(doc))

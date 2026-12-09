"""Write round-2 reviewer workbooks from validation/round2_sample.json.

Needs openpyxl (run in the build environment, not required on the local machine).
HOLAT is left EMPTY on purpose: every row needs an explicit reviewer decision.
"""
import json, sys
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

if hasattr(sys.stdout, "reconfigure"):          # Windows consoles (cp1251 etc.) cannot print ö, š, ŋ
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "validation" / "round2_sheets"
LANG_NAME = {"uz": "O‘zbek (uz)", "otk": "Qadimgi turkiy (otk)", "tr": "Turk (tr)",
             "az": "Ozarbayjon (az)", "kk": "Qozoq (kk)", "ky": "Qirg‘iz (ky)", "tk": "Turkman (tk)"}
GROUPS = [(["uz", "otk"], "Zebo_Yakhshieva"), (["tr"], "Abdilatif_Meyliyev"),
          (["az"], "Shaxboz_Eshqobilov"), (["kk"], "Mironshoh_Ortikov"),
          (["ky"], "Gulmera_Pardayeva"), (["tk"], "Farrukh_Ishkobilov")]
STATUSES = '"to‘g‘ri,tuzatish kerak,xato,ishonchim komil emas"'
F = "Arial"
YELLOW = PatternFill("solid", fgColor="FFF2CC")
HEAD = PatternFill("solid", fgColor="D9E1F2")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def instructions(ws, reviewer, langs, counts):
    lines = [
        ("TurkicLex-7 v1.1.0 — mutaxassis tekshiruvi, 2-bosqich (DIB-D-26-02436)", True),
        (f"Tekshiruvchi: {reviewer}", False),
        ("Tillar: " + ", ".join(f"{LANG_NAME[l]} — {counts[l]} ta shakl" for l in langs), False),
        ("", False),
        ("NIMA UCHUN 2-BOSQICH", True),
        ("Shakllar endi qoidalar asosida qayta yaratildi. 1-bosqichda tasdiqlangan shakllarning hammasini yangi generator aynan qayta chiqardi.", False),
        ("Bu varaqda 1-bosqichda umuman tekshirilmagan grammatik slotlar va yangi so‘zlardan tanlangan shakllar bor.", False),
        ("", False),
        ("NIMA QILISH KERAK", True),
        ("1) Har bir qatorda shakl grammatik jihatdan to‘g‘rimi va 'Grammatik slot' ga mosmi — tekshiring.", False),
        ("2) HOLAT ustuni BO‘SH. Har bir qatorda ro‘yxatdan bittasini tanlang: to‘g‘ri / tuzatish kerak / xato / ishonchim komil emas.", False),
        ("3) 'tuzatish kerak' bo‘lsa, to‘g‘ri shaklni 'To‘g‘ri shakl' ustuniga yozing. 'xato' yoki 'ishonchim komil emas' bo‘lsa, sababini Izohga yozing.", False),
        ("4) Faqat SARIQ kataklarni to‘ldiring. Boshqa ustunlarni o‘zgartirmang, qator qo‘shmang/o‘chirmang.", False),
        ("5) 'Tanlov sababi' ustuni — bu qator nima uchun tanlangani (ma'lumot uchun).", False),
        ("6) Tayyor bo‘lgach, faylni nomini o‘zgartirmasdan Abdilatif Meyliyevga qaytaring.", False),
        ("", False),
        ("NAMUNA (qanday to‘ldiriladi)", True),
        ("Shakl: kitapın | Slot: N.GEN | HOLAT: tuzatish kerak | To‘g‘ri shakl: kitabın | Izoh: oxirgi p undoshdan oldin b ga aylanadi", False),
        ("", False),
        ("MUHIM", True),
        ("Shakl kam ishlatilsa ham, grammatik jihatdan to‘g‘ri bo‘lsa — 'to‘g‘ri'.", False),
        ("Ishonchingiz komil bo‘lmasa, taxmin qilmang: 'ishonchim komil emas' ni tanlang.", False),
        ("Natijalar maqolada 'mualliflar tomonidan tekshirildi' deb e'lon qilinadi, shuning uchun har bir qatorni haqiqatan tekshiring.", False),
    ]
    for i, (t, bold) in enumerate(lines, 1):
        c = ws.cell(row=i, column=1, value=t)
        c.font = Font(name=F, bold=bold, size=12 if i == 1 else 11)
    ws.column_dimensions["A"].width = 130


def sheet(ws, rows):
    hdr = ["#", "Shakl", "Lemma", "Grammatik slot", "Ma'no", "Bo‘linishi", "Tanlov sababi",
           "HOLAT", "To‘g‘ri shakl (xato bo‘lsa)", "Izoh", "ID"]
    widths = [5, 20, 16, 16, 46, 22, 26, 20, 24, 50, 14]
    for j, (h, w) in enumerate(zip(hdr, widths), 1):
        c = ws.cell(row=1, column=j, value=h)
        c.font = Font(name=F, bold=True)
        c.fill = HEAD
        c.border = BOX
        c.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[c.column_letter].width = w
    reason = {"slot_not_in_round1": "1-bosqichda bu slot yo‘q edi",
              "random_new_item": "yangi so‘z (tasodifiy)"}
    for i, r in enumerate(rows, 1):
        why = reason.get(r["reason"], "qoida ishonchliligi past — albatta tekshiring"
                         if r["reason"].startswith("rule_flag") else r["reason"])
        vals = [i, r["form"], r["lemma"], r["slot"], r["gloss"], r["segmentation"], why,
                None, None, None, r["id"]]
        for j, v in enumerate(vals, 1):
            c = ws.cell(row=i + 1, column=j, value=v)
            c.font = Font(name=F)
            c.border = BOX
            if j in (8, 9, 10):
                c.fill = YELLOW
    dv = DataValidation(type="list", formula1=STATUSES, allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"H2:H{len(rows) + 1}")
    ws.freeze_panes = "B2"


def main():
    data = json.loads((ROOT / "validation" / "round2_sample.json").read_text(encoding="utf-8"))["sample"]
    OUT.mkdir(parents=True, exist_ok=True)
    for langs, who in GROUPS:
        wb = Workbook()
        ws = wb.active
        ws.title = "Ko‘rsatma"
        instructions(ws, who.replace("_", " "), langs, {l: len(data[l]) for l in langs})
        for l in langs:
            sheet(wb.create_sheet(f"{l} - shakllar (2-bosqich)"), data[l])
        name = f"TurkicLex7_tekshiruv2_{'_'.join(langs)}_{who}.xlsx"
        wb.save(OUT / name)
        print(name)


if __name__ == "__main__":
    main()

"""Read-only delivery checks for the PLE development study. Python 3.10+.

Reads generated outputs under an artifact directory. It never opens a reference
solution, changes a grade, extracts a ZIP member or prints project text. Run the
official kit first. A clean report is NOT an engineering certificate.
"""
from pathlib import Path
from collections import Counter
import argparse, json, re, stat, zipfile
from io import BytesIO
from tempfile import TemporaryDirectory

ZIP = {".zip", ".docx", ".xlsx", ".pptx"}
TEXT = {".md", ".txt", ".log", ".csv", ".py", ".json", ".tsv"}
MAGIC = {".pdf":b"%PDF-", ".png":b"\x89PNG\r\n\x1a\n"}
MEMBERS = {".docx":"word/document.xml", ".xlsx":"xl/workbook.xml",
           ".pptx":"ppt/presentation.xml"}
TAGS = {"tool_markup":r"<(?:tool_call|function=|parameter=|tool_response)",
        "placeholder":r"(?i)\[(?:your|my) name\]|\b(?:TODO|FIXME)\b|to be determined|replace this",
        "work_pending":r"(?i)\b(?:pending|incomplete|unverified|provisional|not yet)\b"}
LIMIT = 8*1024*1024

def inspect_stream(stream,ext,size):
    if size==0:
        return {"empty_file"}
    flags=set()
    if ext in ZIP:
        try:
            with zipfile.ZipFile(stream) as z:
                files=z.infolist()
                if len(files)>4096:
                    return {"zip_many_entries"}
                names=set()
                for item in files:
                    parts=item.filename.replace(chr(92),"/").split("/")
                    if not parts[0] or ":" in parts[0] or ".." in parts:
                        flags.add("zip_path_review")
                    if item.filename.casefold() in names:
                        flags.add("zip_duplicate_name")
                    names.add(item.filename.casefold())
                if not any(not i.is_dir() and i.file_size for i in files):
                    flags.add("zip_no_content")
                if ext in MEMBERS and not {MEMBERS[ext],"[Content_Types].xml"}<=set(z.namelist()):
                    flags.add("office_parts_missing")
        except (zipfile.BadZipFile, NotImplementedError, ValueError, OSError, UnicodeError):
            flags.add("zip_unreadable")
    if ext in MAGIC and MAGIC[ext] not in stream.read(1024):
        flags.add("header_mismatch")
    if ext in TEXT:
        if size>LIMIT:
            flags.add("large_text_unread")
            return flags
        try:
            s=stream.read(LIMIT).decode("utf-8-sig")
        except UnicodeError:
            return {"text_encoding_review"}
        if not s.strip():flags.add("blank_text")
        flags.update(name for name,rx in TAGS.items() if re.search(rx,s))
        if ext==".json":
            try:json.loads(s)
            except (ValueError,RecursionError):flags.add("json_unreadable")
    return flags

def audit(folder):
    p=Path(folder)
    if p.is_symlink() or not p.is_dir():
        raise ValueError("Specify a normal directory containing generated task folders.")
    counts=Counter()
    cases=0
    for child in sorted(p.iterdir()):
        if child.is_symlink():
            counts["skipped_link"]+=1
            continue
        if not child.is_dir() or child.name.startswith("."):continue
        cases+=1
        seen=set()
        files=0
        for f in child.rglob("*"):
            rel=f.relative_to(child).parts
            if rel!=("final_message.md",) and rel[0]!="files":continue
            if f.is_symlink() or not f.resolve().is_relative_to(child.resolve()):
                seen.add("skipped_link")
                continue
            info=f.stat()
            if not stat.S_ISREG(info.st_mode):continue
            files+=1
            if info.st_size>LIMIT:
                seen.add("large_file_unread")
                continue
            with f.open("rb") as stream:
                seen.update(inspect_stream(stream,f.suffix.lower(),info.st_size))
        if not files:seen.add("no_readable_delivery")
        counts.update(seen)
    return {"task_folders":cases, "folders_with_flag":dict(sorted(counts.items()))}

def synthetic():
    def test(b,ext):return inspect_stream(BytesIO(b),ext,len(b))
    assert "zip_unreadable" in test(b"broken zip contents",".zip")
    assert test(b"<tool_call>read", ".md")=={"tool_markup"}
    assert test(b"TODO. [My Name]. Pending review.",".md")=={"placeholder","work_pending"}
    assert not test(b'{"answer":1}',".json")
    assert test(b"{", ".json")=={"json_unreadable"}
    assert test(b"", ".md")=={"empty_file"}
    assert test(b"%PDF-1.7", ".pdf")==set()
    assert test(b"bad", ".pdf")=={"header_mismatch"}
    buf=BytesIO()
    with zipfile.ZipFile(buf,"w") as f:f.writestr("a.txt",b"data")
    assert not test(buf.getvalue(),".zip")
    assert test(buf.getvalue(),".xlsx")=={"office_parts_missing"}
    with TemporaryDirectory() as name:
        p=Path(name)/"task"
        (p/"files").mkdir(parents=True)
        (p/"files"/"a.zip").write_bytes(b"bad")
        (p/"files"/"b.zip").write_bytes(b"bad")
        (p/"trajectory.json").write_text("never inspect")
        assert audit(name)=={"task_folders":1,"folders_with_flag":{"zip_unreadable":1}}
    print("11 synthetic checks passed")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",nargs="?")
    parser.add_argument("--self-test",action="store_true")
    a=parser.parse_args()
    if a.self_test:synthetic()
    elif a.folder:print(json.dumps(audit(a.folder),indent=2))
    else:parser.error("Specify an artifacts folder or use --self-test.")

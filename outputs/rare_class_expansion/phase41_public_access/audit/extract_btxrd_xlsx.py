import urllib.request
import io
import zipfile
import openpyxl

url = 'https://ndownloader.figshare.com/files/50653575'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
resp = urllib.request.urlopen(req)
real_url = resp.geturl()
total_len = int(resp.headers.get('Content-Length', 840474929))

class HTTPZipReader(io.RawIOBase):
    def __init__(self, url, size):
        self.url = url
        self.size = size
        self.pos = 0

    def seek(self, offset, whence=io.SEEK_SET):
        if whence == io.SEEK_SET:
            self.pos = offset
        elif whence == io.SEEK_CUR:
            self.pos += offset
        elif whence == io.SEEK_END:
            self.pos = self.size + offset
        return self.pos

    def tell(self):
        return self.pos

    def read(self, size=-1):
        if size == -1:
            size = self.size - self.pos
        if self.pos >= self.size:
            return b""
        end = min(self.pos + size - 1, self.size - 1)
        req = urllib.request.Request(self.url, headers={'User-Agent': 'Mozilla/5.0', 'Range': f'bytes={self.pos}-{end}'})
        with urllib.request.urlopen(req) as r:
            chunk = r.read()
        self.pos += len(chunk)
        return chunk

reader = HTTPZipReader(real_url, total_len)
zf = zipfile.ZipFile(reader)

xlsx_entry = None
for z in zf.filelist:
    if z.filename == 'BTXRD/dataset.xlsx':
        xlsx_entry = z
        break

if xlsx_entry:
    print(f"Reading {xlsx_entry.filename} ({xlsx_entry.file_size} bytes)...")
    content = zf.read(xlsx_entry)
    out_xlsx = 'outputs/rare_class_expansion/phase41_public_access/audit/btxrd_dataset.xlsx'
    with open(out_xlsx, 'wb') as f:
        f.write(content)
    print(f"Saved to {out_xlsx}")

    wb = openpyxl.load_workbook(out_xlsx, data_only=True)
    print("Sheets in workbook:", wb.sheetnames)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    print("Header row:", rows[0])
    print(f"Total rows: {len(rows)-1}")

    import collections
    col_headers = rows[0]
    print("\nFirst 3 data rows:")
    for r in rows[1:4]:
        print(" ", r)

    # Count unique classes and check for Ewing/Chondrosarcoma
    counter = collections.Counter()
    all_values = collections.defaultdict(set)
    for r in rows[1:]:
        for h, v in zip(col_headers, r):
            if v is not None:
                all_values[h].add(str(v))
    for h in col_headers:
        print(f"\nColumn '{h}': {len(all_values[h])} unique values")
        sample_vals = list(all_values[h])[:10]
        print(f"  Samples: {sample_vals}")

    # Search specifically for Ewing or Chondrosarcoma anywhere in the sheet
    matches = []
    for r_idx, r in enumerate(rows[1:], start=2):
        row_str = " ".join([str(x) for x in r if x is not None]).lower()
        if 'ewing' in row_str or 'chondro' in row_str or 'sarcoma' in row_str:
            matches.append((r_idx, row_str[:150]))
    print(f"\nTotal sarcoma/ewing/chondro matches in dataset: {len(matches)}")
    for m in matches[:15]:
        print("  Row:", m[0], m[1])

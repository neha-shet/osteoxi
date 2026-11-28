import urllib.request
import struct
import io
import zipfile

url = 'https://ndownloader.figshare.com/files/50653575'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
resp = urllib.request.urlopen(req)
real_url = resp.geturl()
total_len = int(resp.headers.get('Content-Length', 840474929))

# Need a virtual file-like object that supports seeking with Range requests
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
print("Total entries in zip:", len(zf.filelist))
csv_entry = None
for z in zf.filelist:
    if z.filename.endswith('.csv') or 'dataset' in z.filename.lower():
        print("Found CSV:", z.filename, z.file_size)
        csv_entry = z

if csv_entry:
    content = zf.read(csv_entry).decode('utf-8', errors='ignore')
    out_csv = 'outputs/rare_class_expansion/phase41_public_access/audit/btxrd_dataset.csv'
    with open(out_csv, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Saved dataset.csv to {out_csv}, length: {len(content)}")
    lines = content.strip().split('\n')
    print("Header:", lines[0])
    print("Row count:", len(lines)-1)
    import collections
    classes = collections.Counter()
    for l in lines[1:]:
        parts = l.split(',')
        if len(parts) > 1:
            classes[parts[1]] += 1
    print("Classes found:")
    for c, cnt in classes.most_common():
        print(f"  {c}: {cnt}")

import os
import sys

# 스크립트 위치를 기준으로 parse_gff.py 를 불러온다 (다른 폴더에서 실행해도 동작하도록)
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from parse_gff import read_gff


def parse_attributes(text):
    """9번째 열 '이름=값;이름=값;...' 을 딕셔너리로 바꾼다."""
    attrs = {}
    for item in text.split(";"):
        item = item.strip()
        if item == "":
            continue          # 끝에 ; 가 붙어 생긴 빈 칸은 건너뛴다
        if "=" not in item:
            continue          # '=' 이 없는 항목은 건너뛴다
        # 값 안에 '=' 이 또 있을 수 있으므로 첫 번째 '=' 에서만 나눈다
        pos = item.index("=")
        key = item[:pos]
        value = item[pos + 1:]
        attrs[key] = value
    return attrs


# 인자 검사
if len(sys.argv) != 2:
    print("사용법: python3 attr_stats.py <GFF3 파일>")
    sys.exit(1)

gff_file = sys.argv[1]

# 파일 검사
if not os.path.isfile(gff_file):
    print("오류: 파일이 없습니다:", gff_file)
    sys.exit(1)

features = read_gff(gff_file)

# CDS 만 골라서 개수를 센다
cds_count = 0
product_count = 0
hypo_count = 0
gene_count = 0
for f in features:
    if f["type"] != "CDS":
        continue
    cds_count = cds_count + 1
    attrs = parse_attributes(f["attributes"])
    if "product" in attrs:
        product_count = product_count + 1
        if attrs["product"] == "hypothetical protein":
            hypo_count = hypo_count + 1
    if "gene" in attrs:
        gene_count = gene_count + 1

if cds_count == 0:
    print("CDS 주석이 없습니다.")
    sys.exit(1)

hypo_ratio = hypo_count / cds_count * 100

print("전체 CDS 개수:", cds_count)
print("product 가 있는 CDS 개수:", product_count)
print("hypothetical protein CDS 개수:", hypo_count, "(" + str(round(hypo_ratio, 1)) + "%)")
print("gene 이름이 있는 CDS 개수:", gene_count)

import os
import sys

# 스크립트 위치를 기준으로 parse_gff.py 를 불러온다 (다른 폴더에서 실행해도 동작하도록)
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from parse_gff import read_gff

# 인자 검사
if len(sys.argv) != 2:
    print("사용법: python3 gene_stats.py <GFF3 파일>")
    sys.exit(1)

gff_file = sys.argv[1]

# 파일 검사
if not os.path.isfile(gff_file):
    print("오류: 파일이 없습니다:", gff_file)
    sys.exit(1)

features = read_gff(gff_file)

# CDS 만 골라내고 길이를 계산한다
cds_list = []
for f in features:
    if f["type"] == "CDS":
        f["length"] = f["end"] - f["start"] + 1
        cds_list.append(f)

if len(cds_list) == 0:
    print("CDS 주석이 없습니다.")
    sys.exit(1)

# 개수, 합계, 최소, 최대, 방향별 개수
total = 0
min_len = cds_list[0]["length"]
max_len = cds_list[0]["length"]
plus_count = 0
minus_count = 0
for c in cds_list:
    total = total + c["length"]
    if c["length"] < min_len:
        min_len = c["length"]
    if c["length"] > max_len:
        max_len = c["length"]
    if c["strand"] == "+":
        plus_count = plus_count + 1
    elif c["strand"] == "-":
        minus_count = minus_count + 1

count = len(cds_list)
mean_len = total / count
mean_aa = mean_len / 3

print("CDS 개수:", count)
print("평균 길이:", round(mean_len, 1))
print("최소 길이:", min_len)
print("최대 길이:", max_len)
print("평균 아미노산 개수:", round(mean_aa, 1))
print("정방향(+) CDS 개수:", plus_count)
print("역방향(-) CDS 개수:", minus_count)
print("CDS 길이 합계:", total)

# 길이 기준으로 내림차순 정렬
def get_length(c):
    return c["length"]

sorted_cds = sorted(cds_list, key=get_length, reverse=True)

print()
print("가장 긴 CDS 5개:")
print("seqid", "start", "end", "strand", "길이", "attributes", sep="\t")
for c in sorted_cds[:5]:
    print(c["seqid"], c["start"], c["end"], c["strand"], c["length"], c["attributes"], sep="\t")

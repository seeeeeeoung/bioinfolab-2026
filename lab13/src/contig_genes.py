import os
import sys

# 스크립트 위치를 기준으로 parse_gff.py 와 lab07/src/fasta.py 를 불러온다
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
sys.path.insert(0, os.path.join(here, "..", "..", "lab07", "src"))
from parse_gff import read_gff
from fasta import read_fasta

# 인자 검사
if len(sys.argv) != 3:
    print("사용법: python3 contig_genes.py <GFF3 파일> <contigs FASTA 파일>")
    sys.exit(1)

gff_file = sys.argv[1]
fasta_file = sys.argv[2]

# 파일 검사
if not os.path.isfile(gff_file):
    print("오류: 파일이 없습니다:", gff_file)
    sys.exit(1)
if not os.path.isfile(fasta_file):
    print("오류: 파일이 없습니다:", fasta_file)
    sys.exit(1)

features = read_gff(gff_file)
seqs = read_fasta(fasta_file)

if len(seqs) == 0:
    print("오류: FASTA 파일에 서열이 없습니다:", fasta_file)
    sys.exit(1)

# contig 마다 길이를 구하고, CDS/tRNA 개수를 0 으로 시작한다
# (유전자가 없는 contig 도 0 으로 남는다)
lengths = {}
cds_counts = {}
trna_counts = {}
for name in seqs:
    lengths[name] = len(seqs[name])
    cds_counts[name] = 0
    trna_counts[name] = 0

# 첫 번째 열(seqid) 기준으로 CDS, tRNA 개수를 센다
missing = {}
for f in features:
    seqid = f["seqid"]
    if seqid not in lengths:
        # FASTA 에 없는 contig 는 따로 기록해 둔다
        if seqid not in missing:
            missing[seqid] = 0
        missing[seqid] = missing[seqid] + 1
        continue
    if f["type"] == "CDS":
        cds_counts[seqid] = cds_counts[seqid] + 1
    elif f["type"] == "tRNA":
        trna_counts[seqid] = trna_counts[seqid] + 1

# contig 길이 기준으로 내림차순 정렬
def get_length(name):
    return lengths[name]

sorted_names = sorted(lengths, key=get_length, reverse=True)

# 결과 출력 (탭 구분)
print("contig", "길이", "CDS", "tRNA", "CDS/1kb", sep="\t")
for name in sorted_names:
    length = lengths[name]
    if length > 0:
        density = cds_counts[name] / length * 1000
    else:
        density = 0.0
    print(name, length, cds_counts[name], trna_counts[name], round(density, 2), sep="\t")

# FASTA 에 없는 seqid 가 있으면 경고를 출력한다
for seqid in missing:
    print("경고: FASTA 에 없는 contig 입니다:", seqid, "(주석", missing[seqid], "개 건너뜀)", file=sys.stderr)

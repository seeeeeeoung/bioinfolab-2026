"""GFF3 주석에서 유전자 ID로 좌표를 찾아 FASTA 서열에서 그 유전자 서열을 잘라 출력한다."""
import sys
import os

# lab07/src/fasta.py 를 불러오기 위해 스크립트 위치를 기준으로 경로를 추가한다
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "..", "lab07", "src"))
from fasta import read_fasta, reverse_complement
from parse_gff import read_gff

# 인자 검사
if len(sys.argv) != 4:
    print("사용법: python3 extract_gene.py GFF3파일 FASTA파일 유전자ID")
    print("예: python3 extract_gene.py ../data/sample.gff ../data/contigs.fa EIHNLLIJ_00001")
    sys.exit(1)

gff_file = sys.argv[1]
fasta_file = sys.argv[2]
gene_id = sys.argv[3]

# 파일 검사
if not os.path.isfile(gff_file):
    print("오류: GFF3 파일을 찾을 수 없습니다:", gff_file)
    sys.exit(1)
if not os.path.isfile(fasta_file):
    print("오류: FASTA 파일을 찾을 수 없습니다:", fasta_file)
    sys.exit(1)

# GFF3 에서 ID 가 일치하는 주석 찾기
features = read_gff(gff_file)
found = None
for feature in features:
    # attributes 는 "ID=...;Name=...;..." 형태이므로 ; 와 = 로 나눈다
    for item in feature["attributes"].split(";"):
        if "=" not in item:
            continue
        key, value = item.split("=", 1)
        if key == "ID" and value == gene_id:
            found = feature
            break
    if found is not None:
        break

if found is None:
    print("ID 를 찾지 못했습니다:", gene_id)
    sys.exit(1)

seqid = found["seqid"]
start = found["start"]
end = found["end"]
strand = found["strand"]

# FASTA 에서 해당 seqid 서열 찾기
seqs = read_fasta(fasta_file)
if seqid not in seqs:
    print("오류: FASTA 파일에 서열이 없습니다:", seqid)
    sys.exit(1)

# GFF3 좌표(1부터 시작, 끝 포함) → 파이썬 좌표(0부터 시작, 끝 미포함)
gene_seq = seqs[seqid][start - 1:end]

# - 가닥이면 역상보 서열로 바꾼다
if strand == "-":
    gene_seq = reverse_complement(gene_seq)

# FASTA 형식으로 출력
print(">" + gene_id + " " + seqid + ":" + str(start) + "-" + str(end) + "(" + strand + ")")
print(gene_seq)

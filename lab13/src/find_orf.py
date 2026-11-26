import os
import sys

# lab07 의 fasta.py 에서 reverse_complement 를 불러온다 (스크립트 위치 기준 경로)
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "..", "lab07", "src"))
from fasta import reverse_complement

STOPS = ["TAA", "TAG", "TGA"]

def find_orfs(seq, frame):
    orfs = []
    start = None
    for i in range(frame, len(seq) - 2, 3):
        codon = seq[i:i + 3]
        if codon == "ATG" and start is None:
            start = i
        elif codon in STOPS and start is not None:
            orfs.append((start, i + 3))
            start = None
    return orfs

# 인자 검사: 서열 하나를 받아야 한다
if len(sys.argv) != 2:
    print("사용법: python3 find_orf.py 서열")
    print("예시: python3 find_orf.py ATGAAATAGCCC")
    sys.exit(1)

seq = sys.argv[1].upper()
L = len(seq)

# 정방향 가닥: 틀 1, 2, 3
for frame in [0, 1, 2]:
    orfs = find_orfs(seq, frame)
    print("틀", frame + 1, ":", orfs)
    for s, e in orfs:
        print("   ", "+", (s, e), seq[s:e], "길이", e - s)

# 역상보 가닥: 틀 -1, -2, -3
# 좌표 바꾸기:
#   역상보 서열 rc 의 j 번째 염기는 원래 서열 seq 의 (L - 1 - j) 번째 염기의 상보 염기이다.
#   rc 에서 찾은 ORF 가 [s, e) 이면 j = s, s+1, ..., e-1 이고,
#   원래 서열에서는 L-1-s 부터 L-e 까지 거꾸로 내려가는 위치가 된다.
#   이 위치들을 작은 수부터 정리하면 L-e 부터 L-s 까지이므로,
#   원래 서열 기준 좌표는 (L - e, L - s) 가 된다. (0부터 시작, 끝은 포함하지 않음)
#   확인: reverse_complement(seq[L-e:L-s]) 는 rc[s:e] 와 같다.
rc = reverse_complement(seq)
for frame in [0, 1, 2]:
    rc_orfs = find_orfs(rc, frame)
    orfs = []
    for s, e in rc_orfs:
        orfs.append((L - e, L - s))
    print("틀", -(frame + 1), ":", orfs)
    for i in range(len(rc_orfs)):
        rs = rc_orfs[i][0]
        re = rc_orfs[i][1]
        s = orfs[i][0]
        e = orfs[i][1]
        # 서열은 역상보 가닥에서 읽은 대로 출력한다 (ATG 로 시작)
        print("   ", "-", (s, e), rc[rs:re], "길이", e - s)

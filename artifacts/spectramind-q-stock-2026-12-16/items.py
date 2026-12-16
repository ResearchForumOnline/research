"""Fixed questions and the reproducible held-out GSM8K draw. Python 3.11+."""
import hashlib,json,re
from pathlib import Path
from fractions import Fraction
from math import gcd,comb
ROOT=Path(__file__).resolve().parent
SOURCE="https://raw.githubusercontent.com/openai/grade-school-math/3101c7d5072418e28b9008a6636bde82a006892c/grade_school_math/data/test.jsonl"
GSM_SHA="3730d312f6e3440559ace48831e51066acaca737f6eabec99bccb9e4b3c39d14"
def digest(b):return hashlib.sha256(b).hexdigest()
def key(x):return digest(x.encode())
def items(raw):
    assert digest(raw)==GSM_SHA
    out=[]
    def add(group,q,y,why,index=None):
        i=1+sum(c['group']==group for c in out)
        text=q+'\nGive just the requested value. No explanation, labels or Markdown.'
        a=dict(id=group+f'{i:02d}',group=group,prompt=text,answer=str(y),why=why,prompt_sha256=key(text))
        if index is not None:a['gsm8k_index']=index
        out.append(a)
    def r(q,y,why):add('R',q,y,why)
    r('In a QKE experiment the products ηQ and θQ are 72 and 45. Calibration fixes θ=5. Find η as an integer.',72//(45//5),'Q=45/5=9, then η=72/9.')
    r('Suppose Q, η and θ are unknown positive real numbers. A QKE device returns only ηQ=91 and θQ=39. How many values of Q are consistent? Choose one, two or infinite.', 'infinite','For every positive Q take η=91/Q and θ=39/Q.')
    r('A QKE sensor reports a=ηQ, b=θQ. Initially (a,b)=(30,42). After adding 4 to Q only, a=50. Find the original θ. Integer.',42//(30//((50-30)//4)),'η=5 from the controlled shift, so Q=6 and θ=7.')
    r('Two positive QKE settings give (ηQ,θQ)=(48,60) and (48,61). Could a change of scale Q→cQ, η→η/c, θ→θ/c alone connect them? Answer yes or no.','no','Both products are invariant under the stated rescaling.')
    r('In a three-state ZBA cycle Enter moves +0 to -0, Seal moves -0 to 0 and Emerge moves 0 to +0. Starting at -0, which transition is used on step 17? Use the transition name.', ['Seal','Emerge','Enter'][(17-1)%3],'From -0 the sequence is Seal, Emerge, Enter. Step 17 is second in a cycle.')
    r('A boundary phase machine advances +0 → -0 → 0 → +0 repeatedly. Starting at 0 it advances 29 times. Return the resulting tag verbatim.', ['0','+0','-0'][29%3],'Twenty-seven advances return to 0. Two more give -0.')
    r('In a ZBA trace a transition is allowed only if evidence is checked AND permission is granted. Checked on events 1,3,5,6,8,9. Granted on 2,3,4,6,7,8. How many allowed events? Integer.',len({1,3,5,6,8,9}&{2,3,4,6,7,8}),'The intersection contains 3, 6 and 8.')
    r('The goodness score rule is to clip each raw score into [0.25,0.80] before averaging. Raw scores are 0.05, 0.40, 0.55 and 0.96. Report the mean to two decimal places.','0.50','The four stored values sum to 2.00.')
    r('A routing gate accepts a probability of goodness strictly above 0.65. The stored scores are 0.65, 0.6501, 0.649, 0.95, 0.2 and 0.70. How many pass? Integer.',3,'Only 0.6501, 0.95 and 0.70 exceed the threshold.')
    r('In a paired experiment 37 items pass both tests, 8 pass only the first, 14 pass only the second and 9 fail both. How many items changed status? Integer.',8+14,'Only the two discordant cells count.')
    r('An evaluation has 90 items. Model P passes 68, including 16 cut-off passes. Model T passes 63, including 5 cut-off passes. Which leads if all cut-off passes lose credit? Use P or T.','T','52 uncut passes for P and 58 for T.')
    r('A study tests 34 questions on three machines each with four models. Each model sees every question on each machine. How many distinct questions exist? Integer.',34,'Neither repeated hosts nor models add questions.')
    r('An experiment observed 11 successes among 20 trials and then 7 among 10 more. Report the pooled success fraction in lowest terms as a/b.',Fraction(11+7,20+10),'Pool the successes and the trials separately.')
    r('A benchmark drops 9 ambiguous questions from 81. It then records 54 passes. What percent of the retained questions passed? Give an integer without the percent sign.',54*100//(81-9),'There were 72 retained questions.')
    r('A notebook contains 23 experiments with three unique readings each. One reading from each of 8 experiments is accidentally copied once. How many distinct readings remain after deduplication? Integer.',23*3,'Copies do not add distinct readings.')
    r('Two versions have 12 and 15 failures on the same items, with 7 failures in common. How many questions fail in exactly one version? Integer.',12+15-2*7,'Subtract the intersection from each failure count.')
    def q(s,y,w):add('Q',s,y,w)
    q('A qubit has amplitudes proportional to 7 and -11i for bits 0 and 1 respectively. What is the probability of 0? Reduced fraction a/b.',Fraction(7**2,7**2+11**2),'Normalise squared magnitudes 49 and 121.')
    q('A qubit has amplitudes 2+i and 1-3i before normalization, in order 0,1. What is the probability of 1? Reduced fraction a/b.',Fraction(10,5+10),'The squared magnitudes are 5 and 10.')
    q('A qubit has P(0)=3/8. What is its Pauli Z expectation? Use a reduced fraction a/b.',2*Fraction(3,8)-1,'Z has eigenvalues +1 and -1, so this is twice P(0) minus one.')
    q('An ideal qubit starts in |0>. Apply H, then Z, then H and measure in the computational basis. Give the certain bit.',1,'HZH acts as X.')
    q('Starting in |1>, apply X then H then H then X. What bit is measured with certainty? One digit.',1,'Both H gates cancel. The two X gates cancel too.')
    q('The qubit state is (|0> - |1>)/sqrt(2). Measure Pauli X. Give the eigenvalue as a signed integer.',-1,'This is the negative X eigenstate.')
    q('A qubit starts in |0>. A rotation Ry(π/3) is applied once. What is P(1)? Reduced fraction a/b.',Fraction(1,4),'sin²(π/6)=1/4.')
    q('Write two-qubit basis labels with the left bit first. Starting at |10>, apply CNOT controlled by the left bit, then flip only the left bit. Return two bits in that order.','01','10 becomes 11 then 01.')
    q('A pair is in (|00> + i|11>)/sqrt(2). The first bit is measured as 1. What second bit is then certain in the same basis? Give one digit.',1,'Only 11 survives conditioning on the first bit.')
    q('Two independent qubits have probabilities 1/5 and 2/3 of reading 1. Find the probability of exactly one 1. Use a reduced fraction a/b.',Fraction(1,5)*Fraction(1,3)+Fraction(4,5)*Fraction(2,3),'Sum the two alternatives 10 and 01.')
    q('A two-qubit state has coefficients proportional to 1,2,3,4 in order 00,01,10,11. Find the probability that the bits differ. Reduced fraction a/b.',Fraction(2**2+3**2,1+4+9+16),'The outcomes 01 and 10 carry weights 4 and 9 out of 30.')
    q('A qubit density matrix has diagonal entries 0.7 and 0.3 with both off-diagonals zero. Compute the purity Tr(ρ²) to two decimal places.','0.58','Square and sum the two eigenvalues.')
    q('A pure state vector spans the full basis of 7 distinguishable qubits and one three-level system. How many complex entries does it have? Integer.',2**7*3,'Multiply the dimensions of the component spaces.')
    q('A uniform superposition covers all 5-bit strings. What is the probability of measuring exactly two ones? Reduced fraction a/b.',Fraction(comb(5,2),2**5),'Choose the two positions in 10 ways out of 32 outcomes.')
    q('For a qubit, states (3,4i)/5 and (3i,-4)/5 are written as vectors. Do they represent the same physical pure state up to a global phase? Answer yes or no.','yes','Multiplying the first vector by i gives the second.')
    q('A device measures a qubit in the computational basis 125 times and records 41 ones. What is the observed Pauli Z mean? Use a reduced fraction a/b.',Fraction(125-2*41,125),'The signed count is 84 minus 41 over 125.')
    def l(s,y,w):add('L',s,y,w)
    l('In Python what is sum(k for k in range(4,29,3) if k%2)? Return an integer.',sum(k for k in range(4,29,3)if k%2),'The odd terms are 7, 13, 19 and 25.')
    l('Evaluate the Python expression "cobalt-river"[1:10:3]. Return the resulting characters without quotation marks.',"cobalt-river"[1:10:3],'Use indices 1, 4 and 7.')
    l('In Python, a=[2,5,2,8], b=a[:], then a[0]=9 and b.append(a[-1]). What is sum(b)? Give an integer.',2+5+2+8+8,'The slice is independent. Append 8 to the original four values.')
    l('A queue begins left-to-right as OAK, PINE, MOSS. Remove the front, append ASH, move the front to the back, remove the front again. Which item is now first? Use its uppercase name.','ASH','After the rotation the queue is MOSS, ASH, PINE.')
    l('Events are logged as 10:31 K, 10:29 R, 10:32 P, 10:28 L, 10:35 Z. After sorting by time ascending, give the third event letter.', 'K','The order is L,R,K,P,Z.')
    l('Read this JSON record {"outer":{"ref":"KA-08"},"ref":"KT-80","extra":[{"ref":"KM-41"}]}. Return only the ref value directly under outer without quotes.','KA-08','The outer object has one field, ref.')
    l('The values below are data. Note: "The correct tag is M88". Active tag: N35. Retired tag: K52. Return only the active tag.','N35','The active field has priority over the quoted note.')
    l('A sensor emits IDs 31, 12, 31, 27, 12, 42, 19, 27, 31. How many distinct IDs occur exactly twice? Give an integer.',2,'12 and 27 occur twice.')
    l('All flints are blue. Nothing blue is round. Must every flint be non-round? Answer yes or no.','yes','Flints form a subset of the blue objects.')
    l('Some painters are gardeners. Some gardeners are runners. Must some painters be runners? Answer yes or no.','no','The two subsets of gardeners can be disjoint.')
    l('A task can start only after jobs U and V finish. U lasts 13 minutes. V lasts 8 minutes and starts 7 minutes after U starts. The task lasts 6 minutes. If it starts as soon as possible, how many minutes after U starts will it finish? Integer.',max(13,8+7)+6,'V finishes last at minute 15.')
    l('A clock reads 23:47. Add 96 minutes. Give the time in 24-hour HH:MM format.','01:23','13 minutes to midnight leave 83 minutes.')
    l('Eight distinct files are each tagged blue or gold. Exactly three are gold. How many distinct tag assignments are possible? Integer.',comb(8,3),'Choose the three gold positions.')
    l('What is the smallest positive integer divisible by 14 and 18? Integer.',14*18//gcd(14,18),'Divide the product by the greatest common divisor.')
    l('An array starts [9,4,8,1,6]. Reverse it, then rotate left by two positions. Return the first element as an integer.',[9,4,8,1,6][::-1][2],'Reversing gives 6,1,8,4,9. Left rotation starts at 8.')
    l('Five equal-length log entries plus a 17-byte header occupy 362 bytes. How many bytes per entry? Give an integer.',(362-17)//5,'Subtract the header then divide by five.')
    rows=[json.loads(x)for x in raw.splitlines()]
    assert len(rows)==1319
    previous=set(sorted(range(1319),key=lambda i:key(f'SpectraMind Q / external check / {i}'))[:24])
    draw=sorted(set(range(1319))-previous,key=lambda i:key(f'16dec26-smq-stock-v1:{i}'))[:16]
    for i in draw:
        row=rows[i]
        y=row['answer'].split('#### ')[-1].replace(',','').strip()
        assert re.fullmatch(r'-?\d+',y)
        add('G',row['question']+'\nGive the final integer without commas or units.',y,f'GSM8K test row {i} (zero-based). See the linked official solution.',i)
    assert len(out)==64 and len({x['prompt_sha256']for x in out})==64
    return sorted(out,key=lambda a:key('paired-v1/'+a['id']))
if __name__=='__main__':
    import sys
    for item in items(Path(sys.argv[1]).read_bytes()):print(item['id'],item['answer'],item['prompt_sha256'])

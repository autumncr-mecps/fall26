Exam scripts: one file per question type.
1. Open the file that matches the question.
2. Change the numbers in the INPUTS block at the top.
3. Run it:  python3 <filename>
The ANSWER line is the result. The lines above it show the steps.
Each file starts set to a quiz or lecture example, so you can see a known answer first.

QUIZ QUESTION TYPES
01 linear code: detect / correct        11 16QAM decode + pattern probability
02 linear code: fix received words      12 CDMA decode
03 CRC: build codeword                  13 ALOHA: G, attempts
04 CRC: check and correct               14 ALOHA: max number of sensors
05 linear and cyclic check              15 ToA localization
06 outage probability                   16 RSS localization
07 max distance for a probability       17 clock offset
08 fit n and sigma                      18 clock drift
09 co-channel interference              19 fingerprinting
10 OFDM modulation choice               20 Q(z), inverse Q, W <-> dBm

extra_lecture_only/ holds scripts for types that appear in the slides but
not on the quizzes (Hamming 7,4, cyclic polynomials, min transmit power,
free space with gains, TDoA, DV-hop, FDMA/TDMA, BPSK). Ignore unless needed.

Notes from the lectures
- Bit error probability: p = Q(A / sqrt(2*N0)), N0 = the noise variance given.
  With variance 0.01 and A = 1 this is Q(7.07), the Q(7) on the quiz.
- CRC/cyclic correction (lecture): corrected word = received XOR remainder.
- Lecture rounds Qinv(1%) to 2.3 and Qinv(5%) to 1.65.

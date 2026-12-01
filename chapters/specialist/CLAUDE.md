# Year 12 VCE Specialist Mathematics (chapters/specialist/)

Read the shared rules in the root `CLAUDE.md` too. This file adds what is specific to Specialist.

Units 3 & 4, VCAA study design 2023–2027.
Targets the hard VCAA exam questions and follows the **Cambridge** Specialist Mathematics 3&4 textbook (Evans et al., 2023) and the teacher's "12MSP" chapter notes.
Chapter folders:
- `ch01` Preliminary topics: Skill 1 rational parametric paths (1G; Examples 1-2, Q1-Q3), Skill 2 conics from a general equation with a parameter (1E-1F; Example 3, Q4-Q6).
- `ch02` Logic and proof: three induction skills (2E). Skill 1 steer the step (sums, divisibility; Examples 1-2, Q1-Q3); Skill 2 inequalities and the starting value n0 (Example 3, Q4-Q6); Skill 3 induction beyond sums: nth derivatives and sequences (Example 4, Q7-Q9; opens with a 'needs Methods calculus' warning).
- `ch03` Circular functions: Skill 1 max/min with sin and cos mixed (3D; Example 1, Q1-Q3); Skill 2 inverse circular functions: compositions and parameters (3C; Examples 2-3, Q4-Q6).

## What the class has been taught

Record confirmed facts here as the teacher answers. If something you need isn't listed, ask the teacher before relying on it.

- Chapter 3 (Cambridge 3A-3D; 3E sums and products is skipped/enrichment): reciprocal functions sec, cosec, cot; identities 1 + tan² = sec² and 1 + cot² = cosec²; compound and double angle formulas; inverse circular functions; solving equations; max/min by substitution (Cambridge Example 18 = notes Example 20).
- Hyperbolas and ellipses from Specialist Units 1 & 2, including sketching and asymptotes.
- Chapter 1 (Cambridge 1A-1H): circular functions, sine/cosine rules, sequences and series, modulus, circles, ellipses and hyperbolas (completing the square; the textbook notes an ellipse equation can give a point or nothing), parametric equations (sec/tan hyperbolas included), pseudocode. The teacher's Chapter 1 assignment uses completing the square for ellipse area and hyperbola asymptotes, and parametric domain/range/Cartesian equation (e.g. x = (1+t)/(2+t), y = (3+t)/(4+t)).
- Chapter 2 (Cambridge 2A-2C, 2E; 2D telescoping skipped): proof techniques, quantifiers, inequalities with (A-B)^2 >= 0 and AM-GM, induction (series, divisibility, inequalities).
- **Teacher's view of proof extension:** the VCAA proof questions (2023 sample to 2025) are mostly routine. Induction is examined at about 4 marks in nearly every Exam 1, so the extension work is on the inductive step: steering to the target, inequalities with n0 and an extra inequality, and nth-derivative induction (2023 Exam 1 Q8). Number-theory skills (remainders, factor pairs) and AM-GM equality were judged not relevant to the exams.
- **Calculus:** Skill 3 of Chapter 2 needs Methods differentiation (product rule, chain rule, e^{ax}, sin, cos); the page warns students. Don't assume other calculus without asking.
- **Not yet taught (start of year): vector calculus and kinematics.** Students cannot differentiate r(t). Write paths as `x = ..., y = ...` (not r(t) = x i + y j), and use distance, not speed, until the teacher says vector calculus has been covered.

## Specialist-specific house style

- Same layout as Methods: VCAA exam layout, marks on the right, parts listed vertically, tags "Tech-free" / "Tech-active".
- Practice: start with **3 practice questions per skill** after the worked example.
- **Parametric paths (teacher's direction):** extension means more than "find the Cartesian equation". Students should describe the whole motion: the equation, the x- and y-values actually reached, missing points, start and finish (or "no starting point" when t has no smallest value), and the direction as t increases. Direction is reasoned from "as t increases, ..." and tables of t-values (no calculus).
- A skill header may omit the "(section)" bracket when the skill is not tied to a textbook section; the reader then shows just "Skill n".
- No MCQ section yet (can be added in the back file, as in Methods).

## Open questions from the teacher (not yet answered)

- **Ch1 Skill 1 (not yet reviewed):** rational paths. Example 1: x = 1/(1+t^2), y = t/(1+t^2) (circle x^2 + y^2 = x minus the origin; motion). Example 2 (teacher's request, the assignment Q7): x = (1+t)/(2+t), y = (3+t)/(4+t): domain R\{1, 3/2}, range R\{1/2, 1}; each banned t removes a value from the other coordinate; hyperbola y = (2-x)/(3-2x) with a hole at (1, 1). Q1 line y = x + 1 with (0, 1) missing; Q2 x = t + 1/t, y = t - 1/t; Q3 unit circle minus (-1, 0), t in [0, k].
- **Ch1 Skill 2 (new, chosen from the assignment, not yet reviewed):** x^2 - 2x + ky^2 = k through every case (ellipse, circle, two vertical lines, hyperbola either way, crossing lines). Q4 ellipse/point/empty, area and touching the x-axis; Q5 hyperbolas sharing asymptotes with the k = 1 line pair; Q6 ax^2 + 4y^2 - 8y = 0 through (0,0) and (0,2), perpendicular asymptotes at a = -4.
- **Ch2 (new, not yet reviewed):** Ex1 sum of n(n+2); Ex2 3^{2n}+7 div 8; Q1 sum (i+1)2^i = n 2^{n+1}; Q2 sum k*k! = (n+1)!-1; Q3 a^n - 1 div a - 1, 8^n - 1, 5^n - 4n - 1 div 16; Ex3 3^n > n^3 (fails only at n=3, n0=4); Q4 2^n > n^3 (n0=10); Q5 n! > 3^n (step works from k=2, but n0=7); Q6 sum 1/i^2 <= 2 - 1/n (prove the stronger statement); Ex4 nth derivative of x^2 e^x; Q7 x e^{-x}; Q8 a_{n+1} = sqrt(2 + a_n) bounded and increasing; Q9 nth derivative of sin 2x.
- **Ch3 Skill 1 (not yet reviewed, teacher says it may change):** max/min by rewriting in one trig function, distance from a point; Q3d (base station at (k, 0)) is the parameter question.
- **Ch3 Skill 2 (new, chosen from the VCAA bank, not yet reviewed):** Ex2 cos(arcsin(ax + 1)): domain by sign of a, range [0, 1], domain = range at a = -2; Ex3 range of |2 arcsin x - a| switches at |a| = pi. Q4 read a, b from arcsin(ax + b) endpoints, then cos^{-1}(px + q) increasing gives the same inside; Q5 tan(arccos x) sign, sin(2 arccos x) and its maximum; Q6 range of |arccos x - a|, two answers a = -pi/2 or 3pi/2.
- **VCAA bank analysis (2020-2026, 465 questions):** the pure Chapter 3 topics examined are inverse circular compositions/transformations (about one MCQ a year plus 2021 NHT E1 Q4, now Ch3 Skill 2), reciprocal trig graphs with a parameter (2023 A3, 2021 A1, A3, 2020 A4: candidate Ch3 Skill 3), exact values with quadrant signs (mostly routine; 2024 A4 half-angle sign is the trap), and max/min (Ch3 Skill 1). Most other trig in the bank sits inside calculus, vectors and complex numbers.
- **Possible future skill:** trig parametric paths (x = sec t, y = tan t giving one branch; x = cos t, y = cos 2t giving a piece of a parabola; the t = tan(theta/2) link to Ch1 Q3's circle). Removed from the rational-paths skill at the teacher's request.
- Should a short MCQ set be added, and should speed versions of the Ch3 max/min skill be added once vector calculus is taught?

# Certified computation of Jacobi polynomial roots

Computing a polynomial root to many decimal places requires more than a small Newton correction. A reliable result must establish which root was found, bound its distance from the computed value, and justify the final decimal rounding. JacobiRoots combines arbitrary-precision Newton iteration with a separate mathematical certificate that addresses all three questions. Its successful certification status means that the requested roots have been identified and their displayed values are correctly rounded to the requested number of decimal places.

The method applies to the Jacobi polynomial $P_n^{(\alpha,\beta)}(x)$, with rational parameters $\alpha,\beta>-1$. These polynomials are orthogonal on $(-1,1)$ for the positive weight

$$
w(x)=(1-x)^\alpha(1+x)^\beta.
$$

Their degree-$n$ polynomial has $n$ distinct real roots in that interval. Legendre polynomials occur when $\alpha=\beta=0$, and the symmetric family $\alpha=\beta$ includes the Chebyshev cases. These properties make Jacobi roots useful as Gaussian quadrature nodes and give the computation a strong mathematical structure. [NIST DLMF, definitions](https://dlmf.nist.gov/18.3), [NIST DLMF, zeros](https://dlmf.nist.gov/18.2#vi).

The [JacobiRoots implementation](https://github.com/rezochika/JacobiRoots/blob/6d76823d6e78cd7ec85e810c978949f1dbacd25c/main.cpp) uses two arithmetic layers: floating-point arithmetic proposes accurate candidates, while exact integer arithmetic and outward-rounded interval arithmetic establish the certificate. The computation proceeds through candidate generation, a residual enclosure, root identification, and decimal rounding verification.

The central representation is a real symmetric tridiagonal matrix:

$$
J_n=
\begin{pmatrix}
a_0&b_1&&&\\
b_1&a_1&b_2&&\\
&b_2&a_2&\ddots&\\
&&\ddots&\ddots&b_{n-1}\\
&&&b_{n-1}&a_{n-1}
\end{pmatrix},
\qquad b_k>0.
$$

Its eigenvalues are precisely the roots of $P_n^{(\alpha,\beta)}$. This correspondence follows from the three-term recurrence for orthogonal polynomials and is a classical foundation of Gaussian quadrature computation. [NIST DLMF, quadrature and Jacobi matrices](https://dlmf.nist.gov/3.5#vi).

Writing $s=\alpha+\beta$, the diagonal entries are

$$
a_0=\frac{\beta-\alpha}{s+2},\qquad
a_k=\frac{\beta^2-\alpha^2}{(2k+s)(2k+s+2)}
\quad(k\geq1).
$$

The squared off-diagonal entries are

$$
b_1^2=\frac{4(1+\alpha)(1+\beta)}{(s+2)^2(s+3)}
$$

and

$$
b_k^2=
\frac{4k(k+\alpha)(k+\beta)(k+s)}
{(2k+s)^2(2k+s+1)(2k+s-1)}
\quad(k\geq2).
$$

The separate formulas for $a_0$ and $b_1^2$ avoid removable singularities in the more general expressions. Because the parameters are rational, every $a_k$ and $b_k^2$ can be constructed exactly. The numbers $b_k$ may be irrational, but their squares are sufficient for Newton evaluation and Sturm counting; certification encloses their square roots rigorously.

This matrix representation also avoids expanding a high-degree polynomial into its monomial coefficients. If $J_i$ is the leading $i$-by-$i$ block of $J_n$, define

$$
q_i(x)=\det(xI-J_i).
$$

Expansion of a tridiagonal determinant gives

$$
q_0=1,\qquad q_1=x-a_0,
$$

$$
q_i=(x-a_{i-1})q_{i-1}-b_{i-1}^2q_{i-2}.
$$

The polynomial $q_n$ is monic and has the same roots as $P_n^{(\alpha,\beta)}$. The implementation uses the scaled sequence $R_i=2^i q_i$:

$$
R_0=1,\qquad R_1=2(x-a_0),
$$

$$
R_i=2(x-a_{i-1})R_{i-1}-4b_{i-1}^2R_{i-2}.
$$

Differentiating alongside this recurrence, starting with $R_0'=0$ and $R_1'=2$, gives

$$
R_i'=2R_{i-1}
+2(x-a_{i-1})R_{i-1}'
-4b_{i-1}^2R_{i-2}'.
$$

A single pass therefore evaluates the Newton correction $R_n/R_n'$ using $O(n)$ arithmetic operations. The factors $2^i$ cancel in the ratio, so the correction is exactly the one associated with the monic characteristic polynomial:

$$
x_{\mathrm{new}}=x-\frac{R_n(x)}{R_n'(x)}.
$$

Initial candidates come from inexpensive estimates followed by a search safeguarded by approximate Sturm counts. The approximate counts of eigenvalues above trial points guide bracket updates for a selected root. For general parameters, the starting calculation shifts and scales the matrix to accommodate roots concentrated near an endpoint or within a very narrow interval. Newton refinement then uses MPFR arithmetic with increasing precision.

These numerical decisions affect speed and the chance that the first candidate will certify. They do not supply the final proof. A candidate that stops improving still has to pass the certificate.

When $\alpha=\beta$, the diagonal entries vanish and

$$
P_n^{(\alpha,\alpha)}(-x)=(-1)^nP_n^{(\alpha,\alpha)}(x).
$$

The implementation computes only the positive roots. Their negatives follow by reflection, and odd degree contributes an exact central root at zero. The default output for this symmetric case consequently lists the positive roots; the symmetry completes the mathematical root set.

To turn a candidate into a rigorous enclosure, the program chooses a binary scale $S=2^B$ and truncates the Newton candidate to an exact rational center

$$
c=\frac{M}{S}.
$$

It also constructs a nonzero approximate eigenvector. Starting with $p_{-1}=0$, $p_0=1$, and $b_0=0$, it evaluates the orthogonal-polynomial recurrence

$$
p_{i+1}=
\frac{(c-a_i)p_i-b_i p_{i-1}}{b_{i+1}}
\qquad(0\leq i<n-1)
$$

in floating-point arithmetic, then truncates the entries to exact fixed-point values:

$$
v_i=\frac{V_i}{S}.
$$

The construction starts with $v_0=1$, which guarantees $v\ne0$. Once the integers $M,V_0,\ldots,V_{n-1}$ are fixed, the center and vector are exact mathematical objects. Floating-point inaccuracies in generating the vector are absorbed into the residual that is measured next.

Let

$$
r=J_n v-cv.
$$

For every real symmetric matrix and every nonzero vector,

$$
\min_j|\lambda_j-c|
\leq
\frac{\|J_n v-cv\|_2}{\|v\|_2},
$$

where $\lambda_j$ are the eigenvalues. The proof is short. Expand $v$ in an orthonormal eigenbasis, $v=\sum_j\gamma_j u_j$. Then

$$
\|J_n v-cv\|_2^2
=\sum_j\gamma_j^2(\lambda_j-c)^2
\geq
\left(\min_j|\lambda_j-c|\right)^2
\sum_j\gamma_j^2.
$$

Since $\sum_j\gamma_j^2=\|v\|_2^2$, division gives the bound for any real center $c$.

The implementation obtains an upper bound on this residual ratio through exact integer enclosures. It computes integers satisfying

$$
A_i^-\leq Sa_i\leq A_i^+,\qquad
L_i\leq Sb_i\leq U_i.
$$

The diagonal bounds use exact floor and ceiling operations. For an off-diagonal entry, integer square roots of the scaled rational $b_i^2$ produce lower and upper bounds, with an exact test deciding whether the upper bound needs an extra unit.

For row $i$, with $0\leq i<n$, the residual satisfies

$$
S^2r_i
=(Sa_i-M)V_i
+(Sb_i)V_{i-1}
+(Sb_{i+1})V_{i+1},
$$

with missing terms omitted at the endpoints. Sign-aware interval multiplication encloses this expression between two integers $\ell_i,h_i$. Setting

$$
E_i=\max(|\ell_i|,|h_i|),\qquad
S_r=\sum_i E_i^2,\qquad
S_v=\sum_i V_i^2
$$

gives

$$
\frac{\|r\|_2}{\|v\|_2}
\leq\frac{\sqrt{S_r}}{S\sqrt{S_v}}.
$$

If $\operatorname{isqrt}(m)=\lfloor\sqrt m\rfloor$, the exact rational

$$
\rho=
\frac{\operatorname{isqrt}(S_r)+1}
{S\,\operatorname{isqrt}(S_v)}
$$

rounds this bound outward: its numerator is increased and its denominator is decreased. The denominator is nonzero because $V_0=S$. Consequently,

$$
I=[c-\rho,c+\rho]
$$

contains at least one true root. This is the numerical enclosure proved by the [residual certification routine](https://github.com/rezochika/JacobiRoots/blob/6d76823d6e78cd7ec85e810c978949f1dbacd25c/main.cpp#L373).

The next question is which root lies in $I$. The residual theorem alone does not identify it. In general all-root mode, the program obtains $n$ enclosures and checks that they are ordered and pairwise disjoint. Each contains an eigenvalue, so the $n$ intervals account for all $n$ distinct roots. Their order proves their indices. In symmetric mode, disjoint positive enclosures, their reflections, and the exact zero when needed give the same completeness argument.

For a single requested root, the program uses rigorous Sturm counts. Number the roots in decreasing order, with index $k=0$ for the largest, and let $N(t)$ count eigenvalues strictly above $t$. The required checks are

$$
N(c+2\rho)=k,\qquad N(c-2\rho)=k+1.
$$

Exactly one eigenvalue lies in the wider interval, and it is the root with index $k$. The residual certificate already places an eigenvalue in the smaller interval $I$, so that eigenvalue must be the requested root.

The counting recurrence uses the pivots

$$
d_1=t-a_0,\qquad
d_{i+1}=t-a_i-\frac{b_i^2}{d_i}.
$$

When the pivots are nonzero, the number of negative pivots equals $N(t)$. During certification, all quantities are enclosed using directed rounding. A pivot interval containing zero makes the count undecided. The implementation can retry with a wider interval and more precision; for Legendre roots it also has a shortcut based on known disjoint analytic bounds. [Root identification routines](https://github.com/rezochika/JacobiRoots/blob/6d76823d6e78cd7ec85e810c978949f1dbacd25c/main.cpp#L456).

A proved enclosure and index still leave the decimal output to check. The -d option requests $d$ digits after the decimal point. The rounding rule is nearest, with exact halfway cases rounded away from zero:

$$
\operatorname{round}_d(x)
=10^{-d}\operatorname{sgn}(x)
\left\lfloor10^d|x|+\frac12\right\rfloor.
$$

If both endpoints of $I$ round to the same value, monotonicity proves that the enclosed root rounds to that value too. This checks the actual decimal boundary rather than relying on a generic estimate such as $\rho<10^{-d}$.

An enclosure can straddle a rounding midpoint even when it is extremely narrow. If it crosses just one midpoint,

$$
t=\frac{2m+1}{2\cdot10^d},
$$

for an integer $m$, the program compares the identified root with $t$ using a rigorous Sturm count. If interval arithmetic cannot decide, it attempts an exact integer evaluation of the characteristic recurrence. When this completes within its size limit, it supplies the sign count and detects whether $t$ itself is a root. This handles both roots close to a midpoint and roots exactly on it. [Decimal certification routines](https://github.com/rezochika/JacobiRoots/blob/6d76823d6e78cd7ec85e810c978949f1dbacd25c/main.cpp#L582).

A small example makes the tie issue concrete:

$$
P_2^{(7/10,-1/2)}(x)
=\frac{3}{200}(4x-1)(28x+23).
$$

Its largest root is exactly $1/4$. At one decimal place, the correctly rounded value is $0.3$. An interval centered at $1/4$ with any positive radius crosses the midpoint between $0.2$ and $0.3$, so shrinking such an interval cannot settle this exact tie. The exact midpoint check proves equality and applies the rounding rule. Swapping the parameters reflects the roots and gives an exact root at $-1/4$, which rounds to $-0.3$.

The reported error radius refers to the printed decimal, rather than to the internal center. If the printed value for the root with proven index $k$ is $z$, the program uses

$$
r_{\mathrm{print}}=\rho+|z-c|,
\qquad
|\lambda_k-z|\leq r_{\mathrm{print}}.
$$

It then rounds the displayed radius upward. For the one-place tie example, JacobiRoots prints:

    root[0] = 0.3  radius <= 5.01e-02

The difference between the exact root $0.25$ and its correctly rounded value $0.3$ is $0.05$. That explains the displayed radius even though the internal enclosure is much narrower. Correct rounding and distance from the printed decimal are related guarantees with different meanings.

The optional -o file writes the internal center rounded to $d+5$ decimal places, together with a valid radius about that value. Those extra five places have an error enclosure; the program's correct-rounding check applies to the requested $d$-place output.

Precision adapts to the certificate. If root separation, identification, or decimal rounding remains unresolved, the default mode increases the working precision and rebuilds the certificates for the affected roots. The implementation permits three such refinement rounds. A user-specified fixed certification scale disables this automatic refinement. If a required check remains unresolved, the program reports an uncertified status and a nonzero exit code. Thus successful certification has a precise meaning, while difficult inputs may require further precision or remain undecided within the available limits.

An uncertified run still prints its values, and how much each line means depends on which check failed:

- **DIGITS_NOT_CERTIFIED.** Completeness or the index is proven, so `root[k]` names the root with index $k$, and its radius bounds $|\lambda_k-z|$. Only the rounding of the roots reported on standard error is unproven. Standard error names the first five and counts the rest.
- **NOT_CERTIFIED (all-roots mode), STURM_FAILED or BRUNS_AND_STURM_FAILED (single-root mode).** The index is not proven. The residual bound holds regardless, so each printed interval $[z-r_{\mathrm{print}},z+r_{\mathrm{print}}]$ contains a zero of $P_n^{(\alpha,\beta)}$, but not necessarily $\lambda_k$. In the symmetric case it may even be a negative zero, or zero itself.

In the second case, standard error says so. In all-roots mode it names the enclosures that overlap a neighbour and, in the symmetric case, those that do not lie above 0, up to five in each list, then a count of the rest. In single-root mode it names the root whose index Sturm counts could not prove (for Legendre, after Bruns' bounds also failed). For example, with a deliberately small fixed scale, `-n 13 -a -1/2 -d 5 -B 1` prints `root[0] = 0.50000  radius <= 3.01e-01`, although the largest zero is about $0.99271$; that interval holds three smaller zeros. Nothing is written to the -o file in an uncertified run.

Each Newton pass and each residual certificate takes $O(n)$ arithmetic operations for one root. Computing all roots typically requires $O(n^2)$ operations per fixed number of passes, while requesting one root avoids computing the others. These counts exclude the cost of multiprecision arithmetic, precision growth, and exact tie handling. Closely clustered roots and large rational parameters can increase those costs substantially.

The correctness argument is an a posteriori mathematical proof for a computed result. Independent regression and adversarial tests provide additional evidence about the implementation, but the per-result guarantee comes from the residual bound, root identification, and decimal comparison. The program performs these checks internally and reports values, radii, and status; its output is not a complete exported proof witness, and the implementation is not formally verified.

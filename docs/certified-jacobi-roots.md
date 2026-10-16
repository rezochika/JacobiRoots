# Certified computation of Jacobi polynomial roots

Computing a polynomial root to many decimal places requires more than a small Newton correction. A reliable result must establish which root was found, bound its distance from the computed value, and justify the final decimal rounding. JacobiRoots combines arbitrary-precision Newton iteration with a separate mathematical certificate that addresses all three questions. Its successful certification status means that the requested roots have been identified and their displayed values are correctly rounded to the requested number of decimal places.

The method applies to the Jacobi polynomial $P_n^{(\alpha,\beta)}(x)$, with rational parameters $\alpha,\beta>-1$. These polynomials are orthogonal on $(-1,1)$ for the positive weight

$$
w(x)=(1-x)^\alpha(1+x)^\beta.
$$

Their degree-$n$ polynomial has $n$ distinct real roots in that interval. Legendre polynomials occur when $\alpha=\beta=0$, and the symmetric family $\alpha=\beta$ includes the Chebyshev cases. These properties make Jacobi roots useful as Gaussian quadrature nodes and give the computation a strong mathematical structure. [NIST DLMF, definitions](https://dlmf.nist.gov/18.3), [NIST DLMF, zeros](https://dlmf.nist.gov/18.2#vi).

The [JacobiRoots implementation](https://github.com/rezochika/JacobiRoots/blob/5fb6e439a5d1d2f905da6b1332611cdf3faa51b9/main.cpp) uses two arithmetic layers: floating-point arithmetic proposes accurate candidates, while exact integer arithmetic and outward-rounded interval arithmetic establish the certificate. The computation proceeds through candidate generation, a residual enclosure, root identification, and decimal rounding verification.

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

contains at least one true root. This is the numerical enclosure proved by the [residual certification routine](https://github.com/rezochika/JacobiRoots/blob/5fb6e439a5d1d2f905da6b1332611cdf3faa51b9/main.cpp#L407).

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

When the pivots are nonzero, the number of negative pivots equals $N(t)$. During certification, all quantities are enclosed using directed rounding. A pivot interval containing zero makes the count undecided. The implementation can retry with a wider interval and more precision; for Legendre roots it also has a shortcut based on known disjoint analytic bounds. [Root identification routines](https://github.com/rezochika/JacobiRoots/blob/5fb6e439a5d1d2f905da6b1332611cdf3faa51b9/main.cpp#L491).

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

for an integer $m$, the program compares the identified root with $t$ using a rigorous Sturm count. If interval arithmetic cannot decide, it attempts an exact integer evaluation of the characteristic recurrence. When this completes within its size limit, it supplies the sign count and detects whether $t$ itself is a root. This handles both roots close to a midpoint and roots exactly on it. [Decimal certification routines](https://github.com/rezochika/JacobiRoots/blob/5fb6e439a5d1d2f905da6b1332611cdf3faa51b9/main.cpp#L619).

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

The optional -o file writes the internal center rounded to $d+5$ decimal places, together with a valid radius about that value. Those extra five places have an error enclosure; the program's correct-rounding check applies to the requested $d$-place output. With -w each line has two more fields: the weight's enclosure midpoint to $d+5$ significant digits, which are not correctly rounded either, and a radius about that value.

Precision adapts to the certificate. If root separation, identification, or decimal rounding remains unresolved, the default mode increases the working precision and rebuilds the certificates for the affected roots. The implementation permits three such refinement rounds. With -w, undecided weights add their own refinements, described under Quadrature weights. A user-specified fixed certification scale disables this automatic refinement. If a required check remains unresolved, the program reports an uncertified status and a nonzero exit code. Thus successful certification has a precise meaning, while difficult inputs may require further precision or remain undecided within the available limits.

An uncertified run still prints its values, and how much each line means depends on which check failed:

- **DIGITS_NOT_CERTIFIED.** Completeness or the index is proven, so `root[k]` names the root with index $k$, and its radius bounds $|\lambda_k-z|$. Only the rounding of the roots reported on standard error is unproven; with -w, the weights listed there may also be undecided, or have no enclosure at all. Standard error names the first five and counts the rest. With -w the weights are still printed.
- **WEIGHTS_NOT_CERTIFIED** (with -w). The zeros are certified. A weight whose enclosure does not fix $d$ significant digits is printed as its enclosure midpoint, rounded to $d$ significant digits, with a valid radius about that value. A weight without an enclosure (for example in -k mode with a small fixed -B) is printed as `weight[k] = undecided`, with the reason on standard error.
- **NOT_CERTIFIED (all-roots mode), STURM_FAILED or BRUNS_AND_STURM_FAILED (single-root mode).** The index is not proven. The residual bound holds regardless, so each printed interval $[z-r_{\mathrm{print}},z+r_{\mathrm{print}}]$ contains a zero of $P_n^{(\alpha,\beta)}$, but not necessarily $\lambda_k$. In the symmetric case it may even be a negative zero, or zero itself.

When the index is not proven, standard error says so. In all-roots mode it names the enclosures that overlap a neighbour and, in the symmetric case, those that do not lie above 0, up to five in each list, then a count of the rest. In single-root mode it names the root whose index Sturm counts could not prove (for Legendre, after Bruns' bounds also failed). For example, with a deliberately small fixed scale, `-n 13 -a -1/2 -d 5 -B 1` prints `root[0] = 0.50000  radius <= 3.01e-01`, although the largest zero is about $0.99271$; that interval holds three smaller zeros. Nothing is written to the -o file in an uncertified run.

## Quadrature weights

With -w the program also certifies the Gauss–Jacobi weight of every zero it prints. If $u_k$ is a unit eigenvector of $J_n$ for $\lambda_k$ and $s=\alpha+\beta$, the Golub–Welsch formula gives

$$
w_k=\mu_0\thinspace(u_k)_0^2,
\qquad
\mu_0=\int_{-1}^1(1-x)^\alpha(1+x)^\beta\thinspace dx=\frac{2^{s+1}\Gamma(\alpha+1)\Gamma(\beta+1)}{\Gamma(s+2)}.
$$

Each weight is printed correctly rounded to $d$ significant digits, again half away from zero, in scientific notation. Its radius is absolute and refers to the printed value; the summary's `max_weight_relradius` is the largest ratio of a weight's exact radius (before it is rounded up for printing) to the lower end of its enclosure, rounded up; it bounds $|\text{printed}-w|/w$. It is `inf` when a weight is printed as `undecided`, and when the root indices are not proven, so that no weights are computed. For Gauss–Legendre with $n=5$ and $d=10$:

    root[0] = 0.9061798459  radius <= 3.87e-11
    weight[0] = 2.369268851e-01  radius <= 4.39e-11

In the symmetric case the output keeps listing the positive zeros only; their mirror images have equal weights. A quadrature rule also needs the zero $0$ when $n$ is odd, so with -w that zero and its weight are printed as well, under the index $\lfloor n/2\rfloor$. It cannot be selected with -k.

**All roots: the product formula.** Once completeness is proven, every zero has a certified enclosure, and the weights follow from the classical formula

$$
w_k=\frac{K}{(1-x_k^2)\prod_{j\ne k}(x_k-x_j)^2},
\qquad
K=(2n+s+1)\thinspace\mu_0\prod_{i=1}^{n}b_i^2.
$$

Here $\mu_0\prod_{i=1}^nb_i^2$ is the squared norm $h_n$ of the monic $q_n$, and $(2n+s+1)h_n$ equals Szegő's constant $C_n$ divided by the square of the leading coefficient of $P_n^{(\alpha,\beta)}$. With $q_n'(x_k)=\prod_{j\ne k}(x_k-x_j)$ this is the classical $w_k=C_n/((1-x_k^2)P_n'(x_k)^2)$. The factor $b_n^2$ lies outside $J_n$ but comes from the same closed form. In the symmetric case the other zeros are the positive enclosures, their mirror images, and the exact $0$ for odd $n$.

Every factor is enclosed from the certified intervals with outward rounding. A difference $c_k-c_j$ of two centers, and each $1\mp c_k$, is formed exactly from the dyadic centers before anything is rounded; rounding the interval ends first would destroy $1-x_0$ when it is tiny. The factor $1-x_k^2$ is enclosed as $(1-x_k)(1+x_k)$. Because $\sum_j1/(1-x_j)=P_n'(1)/P_n(1)=n(n+s+1)/(2(\alpha+1))$ has positive terms,

$$
1-x_0\ \ge\ \frac{2(\alpha+1)}{n(n+s+1)},
\qquad
1+x_{n-1}\ \ge\ \frac{2(\beta+1)}{n(n+s+1)},
$$

which bounds the extreme factors from below even when their enclosures reach $\pm1$.

**The integral $\mu_0$.** When $\alpha$ and $\beta$ are integers or half-integers with $\alpha,\beta\le2^{16}$, $\mu_0$ has a closed form, because $\Gamma(j)=(j-1)!$ and $\Gamma(j+\tfrac12)=(2j)!\sqrt\pi/(4^jj!)$: a rational number for two integers, a rational multiple of $\pi$ for two half-integers, and a rational multiple of $\sqrt2$ for one of each. This covers Legendre, Chebyshev and Gegenbauer weights with integer or half-integer $\lambda$. Otherwise the program evaluates $\ln\mu_0=(s+1)\ln2+\ln\Gamma(\alpha+1)+\ln\Gamma(\beta+1)-\ln\Gamma(s+2)$ with MPFR, whose `lngamma` is correctly rounded in every direction. Each rational argument is enclosed in a tiny interval. $\ln\Gamma$ decreases up to $x_0\approx1.4616$ and increases after it, which gives the bounds; an interval across $x_0$ lies in $[1,2]$, where $|\psi|<0.58$ bounds the variation. For large parameters the $\ln\Gamma$ terms nearly cancel, so the working precision includes their size. With -w the program widens MPFR's exponent range to its maximum. Weights are decided on exact rationals, so $\mu_0$, the constant $K'=4^{n-1}K$ in which all-roots mode carries $K$, and every weight are kept within $2^{\pm2^{24}}$: beyond that, $\mu_0$ or $K'$ is refused with exit code 2 and a weight is left undecided. MPFR's lnGamma prepares a table of Bernoulli numbers on first use. Its cost grows steeply with the precision. For small arguments, such as $\alpha=1/3$, it is about 3 s at $d=5000$ and 43–50 s at $d=10^4$: in the release evidence, `-n 100 -a 1/3 -b -1/4 -k 0 -d 5000 -w` took 3.2–3.3 s (three runs) and `-n 50 -a 1/3 -b -1/4 -k 0 -d 10000 -w` took 43.6–50.5 s (four runs), of which the summary's timers account for only 0.03 s and 0.07 s. Earlier development-build measurements, not repeated for the release, gave about 0.3 s at $d=2500$ and showed that large arguments are cheaper (about 4–6 s for $\alpha=65537$, $\beta=0$ at $d=10^4$, where $\ln\Gamma(\beta+1)=0$ is trivial), unless another argument is small: $\alpha=65537$, $\beta=1/3$ took as long as $\alpha=1/3$. This cost is paid on every run, before the timers start, so the summary's `newton=` and `certificate=` do not show it. The closed forms take milliseconds.

**One root: an eigenvector bound.** With -k the other zeros are unknown, so the program bounds $(u_k)_0$ through the certificate's vector $v$, which has $v_0=1$. Write $\hat v=v/\Vert v\Vert$ and $\hat v=\sum_j\gamma_ju_j$. If no other eigenvalue lies within $\delta$ of the center $c$, then

$$
\delta^2\sum_{j\ne k}\gamma_j^2
\le\sum_j\gamma_j^2(\lambda_j-c)^2
=\Vert(J_n-c)\hat v\Vert_2^2\le\rho^2.
$$

So $\sum_{j\ne k}\gamma_j^2\le\sigma^2$ with $\sigma=\rho/\delta$. Since $1/\Vert v\Vert=\hat v_0=\gamma_k(u_k)_0+\sum_{j\ne k}\gamma_j(u_j)_0$ and the last sum is at most $\sigma$ in absolute value,

$$
|(u_k)_0|\in\left[\frac{1}{\Vert v\Vert}-\sigma,\ \frac{1/\Vert v\Vert+\sigma}{\sqrt{1-\sigma^2}}\right],
$$

valid when $\sigma<1/\Vert v\Vert$; otherwise the weight is left undecided. The gap comes from two Sturm counts: $N(c+g)=k$ and $N(c-g)=k+1$ leave exactly one eigenvalue in $(c-g,c+g]$, so $\delta\ge g$. With $g\ge4\rho$ the certified enclosure lies inside that interval, so the same two counts also prove the index; after a precision raise the interval is reused while the new enclosure stays inside it. For Legendre polynomials Bruns' brackets give $\delta$ directly. Before the certificate, the program takes one Newton step at the certificate's precision $B$ with coefficients rounded to $B$ bits, because the weight's precision is limited by the candidate's.

**Precision.** To first order, the relative error of $w_k$ in all-roots mode is at most $2\rho_kS_k+2\sum_{j\ne k}\rho_j/|x_k-x_j|$, with $S_j=\sum_{i\ne j}1/|x_j-x_i|+2|x_j|/(1-x_j^2)$. Let $\varepsilon=2^{-(\lceil d\log_210\rceil+8)}$, the relative half-width at which $d$ significant digits are normally decided. If every zero satisfies $\rho_j\le\varepsilon/(4nS_j)$, every weight's relative error is at most $\varepsilon/2$. This model only chooses the precision; correctness comes from the outward-rounded products, which are first evaluated with $p_w=\lceil d\log_210\rceil+8+2\operatorname{bitlen}(n)+32$ bits. When a weight is undecided, every zero that violates this condition is raised by its measured deficit, rounded up to a multiple of 64 bits (4 guard bits are added first, except for a zero whose enclosure reaches $\pm1$, whose deficit is measured against the endpoint bounds above), and the products are evaluated again. While a weight is still undecided, up to three ladder rounds $r=0,1,2$ follow. Round $r$ tightens the target to $\varepsilon_r=\varepsilon\,2^{-64\cdot2^r}$; for each undecided weight $w_k$ it raises every zero whose first-order term ($2\rho_kS_k$ for $x_k$ itself, $2\rho_j/|x_k-x_j|$ for another zero) exceeds $\varepsilon_r/(2n)$ by its measured deficit against that target, again rounded up to a multiple of 64 bits (with the endpoint bounds for $x_k$ near $\pm1$), and it evaluates the products with $p_w+64\cdot2^r$ bits. The 64, 128 and 256 bits are therefore margins on the target and on $p_w$, not cumulative increments of the zeros' precision.

In -k mode the bound costs about $\log_2(\Vert v\Vert/\delta)$ bits, which is large for tiny endpoint weights. With a proved gap, the deficit $\log_2(2\rho\Vert v\Vert/(\delta\varepsilon))$ is therefore measured from the first certificate and the precision raised once by that deficit plus 16 bits (if there is no deficit, the weight lies near a rounding boundary and this raise is skipped). If the weight is still undecided, up to three ladder rounds raise the precision by a further 64, 128 and 256 bits in turn, 448 bits in all. Each raise refines the zero at $B'-64$ bits, takes one Newton step at $B'$ and recertifies it with $B=B'$; the weight's interval arithmetic uses $p_w+448$ bits throughout. These raises cost memory: the Newton coefficients of all $n$ rows ($2n$ unless $\alpha=\beta$) are kept at the raised precision $B'\approx B+\log_2(\Vert v\Vert/\delta)$, which is $O(nB')$. In the release evidence, `-n 200000 -a 1000 -b 0 -k 0 -d 20 -w` reached $B'=8753$ with a peak working set of 463 MiB (485 MB) and took 49.3–64.5 s in four runs, nearly all of it in the certificate. Earlier development-build measurements, not repeated for the release, gave 26 MB and 2–3 s for the same command without -w, and suggested about 2.7 GB for $n=10^6$. An explicit large -B with -w and -k has the same $O(nB)$ effect. A fixed -B disables these refinements.

**Rounding and ties.** A weight is decided when both ends of its enclosure round to the same $d$-digit decimal, with a carry into the next power of ten counted as the same value. If neither $\alpha$ nor $\beta$ is an integer, $\mu_0=2^{s+1}\mathrm B(\alpha+1,\beta+1)$ is transcendental (by Schneider's theorem on the Beta function at rational non-integer arguments when $\alpha+\beta\notin\mathbb Z$; by the reflection formula, which makes it a rational multiple of $\pi/\sin\pi\alpha$, when $\alpha+\beta\in\mathbb Z$), while $(u_k)_0^2$ is algebraic, so no weight can lie exactly on a rounding midpoint. Such ties are possible only if at least one parameter is an integer; they are left undecided.

**Statuses.** With -w, a run whose zeros are certified but some weight is undecided reports WEIGHTS_NOT_CERTIFIED and exits with code 1, naming up to five undecided weights on standard error. DIGITS_NOT_CERTIFIED takes precedence and still prints the weights. If the root indices are not proven, no weights are computed, and standard error says so.

## Cost and guarantees

Each Newton pass and each residual certificate takes $O(n)$ arithmetic operations for one root. Computing all roots typically requires $O(n^2)$ operations per fixed number of passes, while requesting one root avoids computing the others. These counts exclude the cost of multiprecision arithmetic, precision growth, and exact tie handling. Closely clustered roots and large rational parameters can increase those costs substantially.

The certificate's grid $2^{-B}$ is absolute: it does not scale with the roots. The starting precision adds the bits that zeros clustered near $\pm1$ need (from the size of the shift relative to the spread of the shifted matrix entries), but it has no term for an arbitrarily small total width of the spectrum around a center near 0. If such zeros lie closer together than about $2^{-B}$ even after the three refinement rounds, their enclosures cannot be separated and the run ends with the indices unproven. The release evidence contains this natural failure: for $n=5$, $\alpha=10^{400}$, $\beta=\alpha+1$ and $d=20$ with -w, the zeros lie within $2.1\cdot10^{-200}$ of 0, about $10^{-200}$ apart; the refinements stop at $B=617$, whose grid $2^{-617}\approx1.8\cdot10^{-186}$ is far coarser, all five enclosures overlap a neighbour, and the status is NOT_CERTIFIED.

In all-roots mode `-j N` spreads the independent per-zero work over up to N workers: candidates, certificates, every refinement round and, with `-w`, every weight pass. Workers only compute; the main process merges their exact results by index and makes every decision about completeness, digits, ties and refinements. The output contract is therefore independent of `-j` and the backend: every printed value, radius, status, diagnostic and `-o` file stays the same; only the `newton=` and `certificate=` times may differ. Workers are threads when the linked MPFR is thread-safe, otherwise processes running the same executable and exchanging exact values over pipes. They end before output is printed. `-j` accepts 1 through 1024 and defaults to the hardware concurrency (or 1 when unknown); `-k` runs, `-j 1`, regions with fewer than two tasks, and small runs stay serial. See [verification](verification.md#parallel-backends--j) for tested coverage and [measurements](related-work.md#measurements) for calibration.

On Windows, the process backend requires Windows 10 or Windows Server 2016 and newer. Workers join a kill-on-close job as part of process creation, so terminating the main process also terminates workers during startup, including while they are suspended. Required job setup or creation-time association failure stops startup with exit code 2.

The correctness argument is an a posteriori mathematical proof for a computed result. Independent regression and adversarial tests provide additional evidence about the implementation, but the per-result guarantee comes from the residual bound, root identification, and decimal comparison. The program performs these checks internally and reports values, radii, and status; its output is not a complete exported proof witness, and the implementation is not formally verified.

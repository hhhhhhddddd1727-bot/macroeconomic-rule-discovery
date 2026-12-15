# Stocks, flows, and the identifying restrictions

The two forecasts test whether a stock's **composition** matters after its current inflow is known. In construction the missing quantity is the age distribution of unfinished homes. In unemployment insurance it is the probability that a continuing claimant will still file next week. Neither is observed in the aggregate series. In each application we show what follows under explicit assumptions and where a forecasting hypothesis takes their place.

## 1. Construction: a lower bound, not a vintage count

The [Census Survey of Construction](https://www.census.gov/construction/soc/definitions.html) distinguishes the start of work from completion. Its [duration tables](https://www.census.gov/construction/nrc/data/time.html) measure the distribution of time from start to completion in permit-issuing places. [Lee (1992)](https://faculty.ucr.edu/~taelee/paper/1992_Oxford_Bulletin_of_Economics_and_Statistics.pdf) already models U.S. starts, completions and work in progress jointly. [Oh, Yang and Yoon (2024)](https://doi.org/10.17016/FEDS.2024.010) study heterogeneity in development times, including stages before construction. The question here is narrower: does subtracting current starts from the quarter-end stock improve a matched forecast of next-quarter completions?

Write $U_t$ for the unfinished stock at the end of quarter $t$ and $S_t,C_t$ for starts and completions over the quarter, all in thousands of single-family homes. Flows are sums of monthly annualized rates divided by twelve. The stock is a point-in-time count and is not divided by twelve.

**Proposition 1 (sharp bound given only stock and starts).** For consistently counted projects, let $O_t$ be unfinished homes started before $t$ and $R_t$ unfinished homes started during $t$. Then

$$M_t=\max\{U_t-S_t,0\}\le O_t\le U_t.$$

**Proof.** Since $U_t=O_t+R_t$ and $0\le R_t\le\min\{U_t,S_t\}$, subtract the bounds on $R_t$ from $U_t$. Given only $U_t$ and $S_t$, any split satisfying these inequalities is feasible if current starts can also leave the stock before quarter-end. Thus neither bound can be tightened from these two counts alone. The lower bound equals the older stock only when $R_t=\min\{U_t,S_t\}$. Independently estimated and seasonally adjusted data need not respect the underlying cohort identity. ∎

Let $f_O$ and $f_R$ denote mean probabilities of completing next quarter for the two cohorts, conditional on information through $t$, with the cohort composition held fixed. Let $J_{t+1}$ count starts next quarter that also finish next quarter. By linearity of expectation,

$$E_t C_{t+1}=f_R U_t+(f_O-f_R)O_t+E_t J_{t+1}.$$

If older unfinished homes are closer to completion, $f_O>f_R$ and a greater older share raises expected completions at fixed $U_t$, hazards and expected same-quarter completions. That inequality is an economic hypothesis: older projects can instead be stalled. Even if it holds, replacing $O_t$ by a lower bound can lose predictive information. Nothing in the proposition requires the resulting forecast to outperform the total-stock benchmark.

For either $B=M$ or $B=U$, denote the trailing conversion factor by

$$r_t(B)=\frac{\sum_{j=0}^{3}C_{t-j}}{\sum_{j=1}^{4}B_{t-j}},\qquad G_t(B)=r_t(B)B_t-C_t,\qquad D_t=S_t-C_t.$$

The forecasting equation is $\widehat{\Delta C}_{t+1}=\alpha+\beta G_t(B)+\gamma D_t$, with $G_t=0$ in the protocol's zero-denominator fallback. The denominator pairs each quarter's completions with the preceding stock. Completions can include homes outside the older proxy, so $r_t(M)$ is a conversion factor, not a probability. It exceeded one in 18 of 100 initial estimation quarters.

Two identities clarify what the comparison identifies. Define the measured stock-flow residual $e_t=U_t-U_{t-1}-S_t+C_t$. Then

$$M_t=[U_{t-1}-C_t+e_t]_+.$$

Without measurement or other stock-flow discrepancies, the proposed maturity measure transforms lagged stock and current completions, not observed project ages. In the initial fit the average $|e_t|$ was 6.946 thousand homes. Moreover, whenever $U_t>S_t$, the forecast can be written

$$\widehat{\Delta C}_{t+1}=\alpha+\beta r_t(M)U_t+\{\gamma-\beta r_t(M)\}S_t-(\beta+\gamma)C_t.$$

Thus, holding $U_t,C_t$ and the conversion factor fixed, the slope on starts is $\gamma-\beta r_t(M)$, not $\gamma$. Since the total-stock comparison also recalculates $r_t$ and refits the coefficients, this is a comparison of two restrictions on the same data, not an experiment on age.

## 2. Labor: a conditional interaction, not an exit-rate estimator

[Gavin and Kliesen (2002)](https://fraser.stlouisfed.org/files/docs/publications/frbslreview/rev_stls_2002_v84_no3.pdf#page=15) study the forecast content of unemployment-insurance claims; [Barnichon and Nekarda (2013)](https://www.federalreserve.gov/pubs/feds/2013/201319/201319abs.html) forecast unemployment from labor-force flows. Those flows differ from benefit accounting. Initial [filings](https://fred.stlouisfed.org/series/ICSA) request an eligibility decision; [continued claims](https://fred.stlouisfed.org/series/CCSA) count continuing filings for a week of unemployment. [Price (2023)](https://www.brendanmichaelprice.com/research/working/Price-ContinuedClaims-20230111.pdf) distinguishes denials, claims that reopen, withdrawals and exhaustion. [Macaluso (2026)](https://www.richmondfed.org/publications/research/economic_brief/2026/eb_26-24) shows why a fall in continuing claims need not imply faster reemployment. The national unemployment rate comes from a [separate household survey](https://www.bls.gov/cps/uiclaims.htm).

Let $K_j$ be the continuing pool at weekly step $j$, $I$ a sustained rate of new filings per week, $a\in(0,1]$ a stylized conversion fraction and $q\in(0,1]$ a constant conditional probability of leaving the pool each week. Assume expected entrants equal $aI$ per week and expected exits conditional on $K_j$ equal $qK_j$. These assumptions abstract from the timing of initial determinations, reentries and duration-dependent exits. They do not identify $q$ with a job-finding probability.

**Proposition 2 (finite-horizon amplification).** For integer $h\ge1$, conditional on $K_0$,

$$E_0[K_h-K_0]=[1-(1-q)^h]\left(\frac{aI}{q}-K_0\right).$$

The marginal response of the expected stock to one additional filing per week rises as the exit probability falls whenever $h>1$.

**Proof.** Subtract $K^*=aI/q$ from the recurrence $E_0 K_{j+1}=(1-q)E_0 K_j+aI$. The gap contracts by $1-q$ each step, proving the first assertion and convergence to the fixed point. Differentiating the equivalent geometric sum gives

$$\partial_I E_0 K_h=a\sum_{j=0}^{h-1}(1-q)^j,\qquad
\partial_q\partial_I E_0 K_h=-a\sum_{j=1}^{h-1}j(1-q)^{j-1}<0\quad(h>1).$$

The result applies to a sustained intake change, not a single filing pulse. ∎

Let $x=\log(I/I_0)$ and $z=\log(q_0/q)$ locally around an interior reference pair $(I_0,q_0)$. The coefficient on $xz$ in the second-order Taylor expansion of conditional expected stock change is

$$\partial_z\partial_x E_0(K_h-K_0)\big|_{0,0}
=a I_0 q_0 \sum_{j=1}^{h-1}j(1-q_0)^{j-1}>0.$$

For orientation, 26 weekly steps approximate six months; the estimated target is the exact six-calendar-month change. A full second-order approximation also contains $x^2$ and $z^2$. Keeping only the interaction is a parsimonious restriction, not an exact Taylor expansion. Only under an additional fixed positive scaling, e.g. $K=\kappa L u/100$ with coverage $\kappa$ and labor force $L$ constant and $u$ in percent, would this sign carry mechanically to unemployment. Neither that scaling nor the identification of $z$ is assumed for the empirical data.

### Observable signals and their competing interpretation

Let $w$ be the last common Saturday of month $t$ and write $\overline{A}_{w;k,n}=n^{-1}\sum_{j=k}^{k+n-1} A_{w-j}$. Before clipping define

$$x_w^*=\log\frac{\overline I_{w;0,4}}{\overline I_{w;4,13}},\qquad
p_w^*=\log\frac{\overline K_{w;4,4}/\overline I_{w;4,4}}{\overline K_{w;8,13}/\overline I_{w;8,13}}.$$

At local equilibrium with constant $a$, $K/I=a/q$, so a log change in this ratio might approximate a log change in inverse exit hazard. Outside equilibrium, the stock adjusts slowly relative to its denominator. Changes in eligibility, filing delays, or a fall in recent filings can raise $K/I$ with no fall in the exit hazard.

In fact, if $g^K_w$ is defined like $x^*_w$ but using $K$, then

$$p^*_w=g^K_{w-4}-x^*_{w-4},\qquad
x^*_w p^*_w=x^*_w g^K_{w-4}-x^*_w x^*_{w-4}.$$

The specification therefore puts equal and opposite weights on two lag interactions before clipping. It can respond to reversals in filings as well as genuine persistence. The shift is four weeks, not necessarily one month. Within each ratio the reference and comparison windows are disjoint; across the two signals some weeks overlap. The empirical rule clips $x^*,p^*$ separately to $[-\log 2,\log 2]$ before multiplying them. Neither cap binds in the initial estimation sample. The algebra for the raw product need not hold for clipped values.

With $m_t=u_t-u_{t-3}$ in percentage points, the direct projection is

$$\widehat{u_{t+6}-u_t}=b_0+b_m m_t+b_x x_t+b_p p_t+b_{xp} x_t p_t.$$

A positive $b_{xp}$ predicts a larger response to new claims when the lagged ratio is high. This is a signed interaction: it also raises the fitted value relative to the same main terms when both signals are negative. It is not a one-sided distress indicator. Its incremental predictive value is evaluated against a separately refitted model without the product; the partial coefficient alone is not that forecast comparison. With a following-month-end information convention, the reference-month gap is six months but the operational lead is shorter.


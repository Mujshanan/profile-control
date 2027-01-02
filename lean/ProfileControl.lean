module

public import Mathlib

open MeasureTheory Set

noncomputable section

namespace ProfileControl

/-- The objective kernel. -/
def K (h : ℝ) : ℝ :=
  if h < 1 then 3 - h else if h < 2 then 2 else 4 - h

/-- The objective kernel is the signed sum of three hinge kernels. -/
lemma K_eq_hinge_kernels (h : ℝ) (hh : h ∈ Set.Icc 0 4) :
    K h = max (1 - h) 0 - max (2 - h) 0 + max (4 - h) 0 := by
  rcases hh with ⟨hh0, hh4⟩
  by_cases h1 : h < 1
  · have hA : max (1 - h) 0 = 1 - h :=
      max_eq_left (by linarith)
    have hB : max (2 - h) 0 = 2 - h :=
      max_eq_left (by linarith)
    have hC : max (4 - h) 0 = 4 - h :=
      max_eq_left (by linarith)
    rw [hA, hB, hC]
    simp [K, h1]
    ring
  · have h1le : 1 ≤ h := le_of_not_gt h1
    by_cases h2 : h < 2
    · have hA : max (1 - h) 0 = 0 :=
        max_eq_right (by linarith)
      have hB : max (2 - h) 0 = 2 - h :=
        max_eq_left (by linarith)
      have hC : max (4 - h) 0 = 4 - h :=
        max_eq_left (by linarith)
      rw [hA, hB, hC]
      simp [K, h1, h2]
      ring
    · have h2le : 2 ≤ h := le_of_not_gt h2
      have hA : max (1 - h) 0 = 0 :=
        max_eq_right (by linarith)
      have hB : max (2 - h) 0 = 0 :=
        max_eq_right (by linarith)
      have hC : max (4 - h) 0 = 4 - h :=
        max_eq_left (by linarith)
      rw [hA, hB, hC]
      simp [K, h1, h2]

/-- The state obtained by integrating the control twice from zero initial data. -/
def GOf (u : ℝ → ℝ) (t : ℝ) : ℝ :=
  ∫ h in Set.Icc 0 t, (t - h) * u h

/-- The objective functional. -/
def J (u : ℝ → ℝ) : ℝ :=
  ∫ h in Set.Icc 0 4, K h * u h

/-- Feasibility at state bound `Gamma`. -/
structure Feasible (Gamma : ℝ) (u : ℝ → ℝ) : Prop where
  integrable : IntegrableOn u (Set.Icc 0 4)
  bound : ∀ᵐ h ∂(volume.restrict (Set.Icc 0 4)), |u h| ≤ 1
  l1 : (∫ h in Set.Icc 0 4, |u h|) ≤ 2
  mean : (∫ h in Set.Icc 0 4, u h) = 0
  state : ∀ t ∈ Set.Icc 0 4, |GOf u t| ≤ Gamma


/-- Multiplication of a feasible control by a hinge kernel preserves
integrability on the compact control interval. -/
lemma hinge_mul_integrable {Gamma : ℝ} {u : ℝ → ℝ}
    (hf : Feasible Gamma u) (t : ℝ) :
    IntegrableOn (fun h => max (t - h) 0 * u h) (Set.Icc 0 4) := by
  have hhinge : ContinuousOn (fun h : ℝ => max (t - h) 0) (Set.Icc 0 4) := by
    exact ((continuous_const.sub continuous_id).max continuous_const).continuousOn
  exact MeasureTheory.IntegrableOn.continuousOn_mul
    hhinge hf.integrable isCompact_Icc

/-- The state hinge integral can be represented on the fixed interval [0,4].
The integrand vanishes on the part of [0,4] lying strictly to the right of t. -/
lemma GOf_eq_common_hinge_integral {u : ℝ → ℝ} {t : ℝ}
    (ht : t ∈ Set.Icc 0 4) :
    GOf u t = ∫ h in Set.Icc 0 4, max (t - h) 0 * u h := by
  have hsubset : Set.Icc 0 t ⊆ Set.Icc 0 4 := by
    intro h hh
    exact ⟨hh.1, le_trans hh.2 ht.2⟩
  have hzero : ∀ᵐ h ∂volume,
      h ∈ Set.Icc 0 4 \ Set.Icc 0 t →
        max (t - h) 0 * u h = 0 := by
    filter_upwards [] with h hh
    rcases hh with ⟨⟨h0, h4⟩, hnot⟩
    have hlt : t < h := by
      by_contra hnotlt
      exact hnot ⟨h0, le_of_not_gt hnotlt⟩
    rw [max_eq_right (sub_nonpos.mpr hlt.le)]
    simp
  have hset :
      (∫ h in Set.Icc 0 4, max (t - h) 0 * u h)
        = ∫ h in Set.Icc 0 t, max (t - h) 0 * u h :=
    MeasureTheory.setIntegral_eq_of_subset_of_ae_sdiff_eq_zero
      measurableSet_Icc.nullMeasurableSet hsubset hzero
  unfold GOf
  rw [hset]
  apply setIntegral_congr_fun measurableSet_Icc
  intro h hh
  change (t - h) * u h = max (t - h) 0 * u h
  rw [max_eq_left (sub_nonneg.mpr hh.2)]

/-- The value function, as a supremum over feasible controls. -/
def C (Gamma : ℝ) : ℝ :=
  sSup {y : ℝ | ∃ u, Feasible Gamma u ∧ J u = y}

/-- A dual certificate.

The field `identity` is currently an explicit certificate hypothesis. It
must ultimately be derived from a pointwise residual-kernel identity for
`phi`; see `docs/lean-identity-proof-plan.md`. -/
structure Certificate (Gamma : ℝ) where
  tau : ℝ
  ap : ℝ
  am : ℝ
  mu : ℝ
  beta : ℝ
  Tp : ℝ
  Tm : ℝ
  phi : ℝ → ℝ
  tau_nonneg : 0 ≤ tau
  ap_nonneg : 0 ≤ ap
  am_nonneg : 0 ≤ am
  mu_nonneg : 0 ≤ mu
  Tp_mem : Tp ∈ Set.Icc 0 4
  Tm_mem : Tm ∈ Set.Icc 0 4
  excess_integrable :
    IntegrableOn (fun h => max (|phi h| - tau) 0) (Set.Icc 0 4)
  prod_integrable :
    ∀ u, Feasible Gamma u →
      IntegrableOn (fun h => phi h * u h) (Set.Icc 0 4)
  kernel_identity :
    ∀ h, h ∈ Set.Icc 0 4 →
      K h = phi h + beta
        + ap * max (Tp - h) 0
        - am * max (Tm - h) 0
        + mu * max (4 - h) 0

/-- The objective identity follows from the certificate's pointwise
residual-kernel identity, the mean-zero constraint, and the fixed-interval
hinge representation of the state. -/
theorem Certificate.identity {Gamma : ℝ} (cert : Certificate Gamma)
    {u : ℝ → ℝ} (hf : Feasible Gamma u) :
    J u = (∫ h in Set.Icc 0 4, cert.phi h * u h)
      + cert.ap * GOf u cert.Tp - cert.am * GOf u cert.Tm
      + cert.mu * GOf u 4 := by
  have hF : IntegrableOn (fun h => cert.phi h * u h) (Set.Icc 0 4) :=
    cert.prod_integrable u hf
  have hB : IntegrableOn (fun h => cert.beta * u h) (Set.Icc 0 4) :=
    hf.integrable.const_mul cert.beta
  have hP : IntegrableOn
      (fun h => cert.ap * (max (cert.Tp - h) 0 * u h))
      (Set.Icc 0 4) :=
    (hinge_mul_integrable hf cert.Tp).const_mul cert.ap
  have hM : IntegrableOn
      (fun h => cert.am * (max (cert.Tm - h) 0 * u h))
      (Set.Icc 0 4) :=
    (hinge_mul_integrable hf cert.Tm).const_mul cert.am
  have hQ : IntegrableOn
      (fun h => cert.mu * (max (4 - h) 0 * u h))
      (Set.Icc 0 4) :=
    (hinge_mul_integrable hf 4).const_mul cert.mu

  let terms : ℕ → ℝ → ℝ
    | 0 => fun h => cert.phi h * u h
    | 1 => fun h => cert.beta * u h
    | 2 => fun h => cert.ap * (max (cert.Tp - h) 0 * u h)
    | 3 => fun h => -(cert.am * (max (cert.Tm - h) 0 * u h))
    | 4 => fun h => cert.mu * (max (4 - h) 0 * u h)
    | _ => fun _ => 0

  have hterms : ∀ i ∈ Finset.range 5,
      Integrable (terms i) (volume.restrict (Set.Icc 0 4)) := by
    intro i hi
    have hi' : i < 5 := Finset.mem_range.mp hi
    interval_cases i
    · simpa [terms] using hF.integrable
    · simpa [terms] using hB.integrable
    · simpa [terms] using hP.integrable
    · simpa [terms] using hM.neg.integrable
    · simpa [terms] using hQ.integrable

  have hsum :
      (∫ h, ∑ i ∈ Finset.range 5, terms i h
        ∂(volume.restrict (Set.Icc 0 4)))
        =
      ∑ i ∈ Finset.range 5,
        ∫ h, terms i h ∂(volume.restrict (Set.Icc 0 4)) :=
    integral_finsetSum (μ := volume.restrict (Set.Icc 0 4))
      (Finset.range 5) hterms

  have hsplit :
      (∫ h in Set.Icc 0 4,
        (((cert.phi h * u h + cert.beta * u h)
          + cert.ap * (max (cert.Tp - h) 0 * u h))
          - cert.am * (max (cert.Tm - h) 0 * u h))
          + cert.mu * (max (4 - h) 0 * u h))
        =
      (∫ h in Set.Icc 0 4, cert.phi h * u h)
        + (∫ h in Set.Icc 0 4, cert.beta * u h)
        + (∫ h in Set.Icc 0 4,
            cert.ap * (max (cert.Tp - h) 0 * u h))
        - (∫ h in Set.Icc 0 4,
            cert.am * (max (cert.Tm - h) 0 * u h))
        + (∫ h in Set.Icc 0 4,
            cert.mu * (max (4 - h) 0 * u h)) := by
    calc
      _ = ∫ h in Set.Icc 0 4, ∑ i ∈ Finset.range 5, terms i h := by
        apply setIntegral_congr_fun measurableSet_Icc
        intro h hh
        simp [terms, Finset.sum_range_succ]
        ring_nf
      _ = ∑ i ∈ Finset.range 5, ∫ h in Set.Icc 0 4, terms i h := hsum
      _ = _ := by
        simp [terms, Finset.sum_range_succ, integral_neg, sub_eq_add_neg]

  have hBeta : (∫ h in Set.Icc 0 4, cert.beta * u h) = 0 := by
    rw [integral_const_mul, hf.mean]
    simp
  have hTp : (∫ h in Set.Icc 0 4,
      cert.ap * (max (cert.Tp - h) 0 * u h))
      = cert.ap * GOf u cert.Tp := by
    rw [integral_const_mul,
      ← GOf_eq_common_hinge_integral (u := u) (t := cert.Tp) cert.Tp_mem]
  have hTm : (∫ h in Set.Icc 0 4,
      cert.am * (max (cert.Tm - h) 0 * u h))
      = cert.am * GOf u cert.Tm := by
    rw [integral_const_mul,
      ← GOf_eq_common_hinge_integral (u := u) (t := cert.Tm) cert.Tm_mem]
  have hFour : (∫ h in Set.Icc 0 4,
      cert.mu * (max (4 - h) 0 * u h))
      = cert.mu * GOf u 4 := by
    rw [integral_const_mul,
      ← GOf_eq_common_hinge_integral (u := u) (t := 4) (by norm_num)]

  calc
    J u = ∫ h in Set.Icc 0 4,
        (((cert.phi h * u h + cert.beta * u h)
          + cert.ap * (max (cert.Tp - h) 0 * u h))
          - cert.am * (max (cert.Tm - h) 0 * u h))
          + cert.mu * (max (4 - h) 0 * u h) := by
      unfold J
      apply setIntegral_congr_fun measurableSet_Icc
      intro h hh
      change K h * u h =
        cert.phi h * u h + cert.beta * u h
          + cert.ap * (max (cert.Tp - h) 0 * u h)
          - cert.am * (max (cert.Tm - h) 0 * u h)
          + cert.mu * (max (4 - h) 0 * u h)
      rw [cert.kernel_identity h hh]
      ring
    _ = (∫ h in Set.Icc 0 4, cert.phi h * u h)
        + (∫ h in Set.Icc 0 4, cert.beta * u h)
        + (∫ h in Set.Icc 0 4,
            cert.ap * (max (cert.Tp - h) 0 * u h))
        - (∫ h in Set.Icc 0 4,
            cert.am * (max (cert.Tm - h) 0 * u h))
        + (∫ h in Set.Icc 0 4,
            cert.mu * (max (4 - h) 0 * u h)) := hsplit
    _ = (∫ h in Set.Icc 0 4, cert.phi h * u h)
        + cert.ap * GOf u cert.Tp - cert.am * GOf u cert.Tm
        + cert.mu * GOf u 4 := by
      rw [hBeta, hTp, hTm, hFour]
      ring

/-- The dual upper bound produced by a certificate. -/
def dualValue (Gamma : ℝ) (cert : Certificate Gamma) : ℝ :=
  2 * cert.tau
    + (∫ h in Set.Icc 0 4, max (|cert.phi h| - cert.tau) 0)
    + (cert.ap + cert.am + cert.mu) * Gamma

/-- Pointwise estimate behind weak duality. The excess term is the dual
contribution of the pointwise constraint `|u| ≤ 1`. -/
lemma pointwise_le {p x tau : ℝ} (_htau : 0 ≤ tau) (hx : |x| ≤ 1) :
    p * x ≤ tau * |x| + max (|p| - tau) 0 := by
  have h1 : p * x ≤ |p| * |x| := by
    calc
      p * x ≤ |p * x| := le_abs_self _
      _ = |p| * |x| := abs_mul p x
  by_cases h : |p| ≤ tau
  · have hex : max (|p| - tau) 0 = 0 :=
      max_eq_right (by linarith)
    rw [hex, add_zero]
    exact le_trans h1 (by
      apply mul_le_mul_of_nonneg_right h (abs_nonneg x))
  · have h' : tau ≤ |p| := le_of_not_ge h
    have hex : max (|p| - tau) 0 = |p| - tau :=
      max_eq_left (by linarith)
    rw [hex]
    have h2 : 0 ≤ (|p| - tau) * (1 - |x|) :=
      mul_nonneg (by linarith) (by linarith)
    nlinarith [h1, h2]

/-- Integral form of the pointwise estimate. -/
lemma integral_phi_le {Gamma : ℝ} (cert : Certificate Gamma)
    {u : ℝ → ℝ} (hf : Feasible Gamma u) :
    (∫ h in Set.Icc 0 4, cert.phi h * u h)
      ≤ 2 * cert.tau
        + ∫ h in Set.Icc 0 4, max (|cert.phi h| - cert.tau) 0 := by
  have hpoint :
      ∀ᵐ h ∂(volume.restrict (Set.Icc 0 4)),
        cert.phi h * u h
          ≤ cert.tau * |u h| + max (|cert.phi h| - cert.tau) 0 := by
    filter_upwards [hf.bound] with h hh
    exact pointwise_le cert.tau_nonneg hh
  have hIntTau :
      IntegrableOn (fun h => cert.tau * |u h|) (Set.Icc 0 4) :=
    hf.integrable.abs.const_mul cert.tau
  have hIntR :
      IntegrableOn
        (fun h => cert.tau * |u h| + max (|cert.phi h| - cert.tau) 0)
        (Set.Icc 0 4) :=
    hIntTau.add cert.excess_integrable
  have hmono := integral_mono_ae (cert.prod_integrable u hf) hIntR hpoint
  rw [integral_add hIntTau cert.excess_integrable,
    integral_const_mul] at hmono
  have htauInt :
      cert.tau * (∫ h in Set.Icc 0 4, |u h|) ≤ cert.tau * 2 :=
    mul_le_mul_of_nonneg_left hf.l1 cert.tau_nonneg
  linarith

/-- Weak duality: every feasible objective value is at most the dual value. -/
theorem J_le_dual {Gamma : ℝ} (cert : Certificate Gamma)
    {u : ℝ → ℝ} (hf : Feasible Gamma u) :
    J u ≤ dualValue Gamma cert := by
  have hphi := integral_phi_le cert hf
  have hTpState : |GOf u cert.Tp| ≤ Gamma := hf.state cert.Tp cert.Tp_mem
  have hTmState : |GOf u cert.Tm| ≤ Gamma := hf.state cert.Tm cert.Tm_mem
  have h4State : |GOf u 4| ≤ Gamma :=
    hf.state 4 (by norm_num)
  have hTp : cert.ap * GOf u cert.Tp ≤ cert.ap * Gamma :=
    mul_le_mul_of_nonneg_left
      (le_trans (le_abs_self _) hTpState) cert.ap_nonneg
  have hTm : -cert.am * GOf u cert.Tm ≤ cert.am * Gamma := by
    have hneg : -GOf u cert.Tm ≤ Gamma :=
      le_trans (neg_le_abs _) hTmState
    have := mul_le_mul_of_nonneg_left hneg cert.am_nonneg
    simpa [mul_neg] using this
  have h4 : cert.mu * GOf u 4 ≤ cert.mu * Gamma :=
    mul_le_mul_of_nonneg_left
      (le_trans (le_abs_self _) h4State) cert.mu_nonneg
  rw [cert.identity (u := u) hf]
  unfold dualValue
  linarith

/-- A feasible primal control meeting a dual certificate with equality
identifies the value function. The three complementarity hypotheses are
written in multiplied form so that inactive atoms are included. -/
theorem C_eq_dual_of_certificate {Gamma : ℝ} (cert : Certificate Gamma)
    {u0 : ℝ → ℝ} (hf0 : Feasible Gamma u0)
    (hphi :
      (∫ h in Set.Icc 0 4, cert.phi h * u0 h)
        = 2 * cert.tau
          + ∫ h in Set.Icc 0 4, max (|cert.phi h| - cert.tau) 0)
    (hTp : cert.ap * GOf u0 cert.Tp = cert.ap * Gamma)
    (hTm : -cert.am * GOf u0 cert.Tm = cert.am * Gamma)
    (h4 : cert.mu * GOf u0 4 = cert.mu * Gamma) :
    C Gamma = dualValue Gamma cert := by
  have hJ : J u0 = dualValue Gamma cert := by
    rw [cert.identity (u := u0) hf0, hphi]
    unfold dualValue
    linarith
  apply le_antisymm
  · refine csSup_le ?_ ?_
    · exact ⟨J u0, ⟨u0, hf0, rfl⟩⟩
    · intro y hy
      rcases hy with ⟨u, hf, hEq⟩
      subst y
      exact J_le_dual cert hf
  · rw [← hJ]
    refine le_csSup ?_ ?_
    · refine ⟨dualValue Gamma cert, ?_⟩
      intro y hy
      rcases hy with ⟨u, hf, hEq⟩
      subst y
      exact J_le_dual cert hf
    · exact ⟨u0, hf0, rfl⟩

/-- A complete primal-dual certificate for one value of `Gamma`. -/
structure RegimeCertificate (Gamma value : ℝ) where
  cert : Certificate Gamma
  u0 : ℝ → ℝ
  feasible : Feasible Gamma u0
  phi_eq :
    (∫ h in Set.Icc 0 4, cert.phi h * u0 h)
      = 2 * cert.tau
        + ∫ h in Set.Icc 0 4, max (|cert.phi h| - cert.tau) 0
  compTp : cert.ap * GOf u0 cert.Tp = cert.ap * Gamma
  compTm : -cert.am * GOf u0 cert.Tm = cert.am * Gamma
  comp4 : cert.mu * GOf u0 4 = cert.mu * Gamma
  value_eq : dualValue Gamma cert = value

theorem C_eq_of_regimeCertificate {Gamma value : ℝ}
    (rc : RegimeCertificate Gamma value) :
    C Gamma = value := by
  rw [← rc.value_eq]
  exact C_eq_dual_of_certificate rc.cert rc.feasible rc.phi_eq
    rc.compTp rc.compTm rc.comp4

/-- Assembly theorem. The remaining mathematical work is exactly the
construction, for every `Gamma ≥ 0`, of a `RegimeCertificate` whose value is
the proposed branch value. This includes the Regime I-III Krawczyk tubes,
the three transition identifications, the differentiated boundary sign
certificates, and the analytic Regime IV-VI inverse branches. -/
theorem master_conditional (value : ℝ → ℝ)
    (h : ∀ Gamma, 0 ≤ Gamma →
      Nonempty (RegimeCertificate Gamma (value Gamma))) :
    ∀ Gamma, 0 ≤ Gamma → C Gamma = value Gamma := by
  intro Gamma hGamma
  obtain ⟨rc⟩ := h Gamma hGamma
  exact C_eq_of_regimeCertificate rc

/-! ## Analytic branch formulas and endpoint algebra -/

/-- Regime 0.5 value formula. -/
def C05 (Gamma : ℝ) : ℝ :=
  Gamma + 5 / 4 - (3 - Real.sqrt (8 * Gamma)) / 2

theorem C05_at_eighth : C05 (1 / 8) = 3 / 8 := by
  norm_num [C05]

/-- Regime V parameterizations. -/
def GammaV (mu : ℝ) : ℝ :=
  (3 * mu ^ 4 - 4 * mu ^ 2 - 6 * mu + 5) / ((mu - 1) ^ 2 * (mu + 1) ^ 2)

def CV (mu : ℝ) : ℝ :=
  -((mu ^ 4 - 8 * mu ^ 3 + 16 * mu ^ 2 - 5)
    / (2 * (mu - 1) ^ 2 * (mu + 1) ^ 2))

theorem V_at_half : GammaV (1 / 2) = 19 / 9 ∧ CV (1 / 2) = 31 / 18 := by
  norm_num [GammaV, CV]

/-- Regime VI parameterizations. -/
def GammaVI (mu : ℝ) : ℝ :=
  (3 * mu ^ 4 - 6 * mu ^ 2 - mu + 3) / ((mu - 1) ^ 2 * (mu + 1) ^ 2)

def CVI (mu : ℝ) : ℝ :=
  (3 * mu ^ 4 - 9 * mu ^ 2 + 4) / (2 * (mu - 1) ^ 2 * (mu + 1) ^ 2)

theorem VI_at_half :
    GammaVI (1 / 2) = 19 / 9 ∧ CVI (1 / 2) = 31 / 18 := by
  norm_num [GammaVI, CVI]

theorem VI_at_zero : GammaVI 0 = 3 ∧ CVI 0 = 2 := by
  norm_num [GammaVI, CVI]

/-- Regime IV state-bound parameterization. -/
def GammaIV (mu : ℝ) : ℝ :=
  -((mu - 2) * (mu ^ 4 - 2 * mu ^ 2 - 2 * mu + 2)) / (mu ^ 2 - 1) ^ 2

/-- The Regime IV residual gap is `-(mu^2 + mu - 1)`, so it closes exactly
at the golden-ratio conjugate. -/
theorem golden_gap :
    ((Real.sqrt 5 - 1) / 2) ^ 2 + (Real.sqrt 5 - 1) / 2 - 1 = 0 := by
  have h : (Real.sqrt 5) ^ 2 = 5 := Real.sq_sqrt (by norm_num)
  nlinarith [h]

/-- Proposed piecewise value, with the implicit branch values and transition
points supplied as parameters. Supplying certificates for this function is
the hypothesis of `master_conditional`. -/
def proposedValue (Gamma0 gI gII gIII : ℝ)
    (valueI valueII valueIII valueIV valueV valueVI : ℝ → ℝ)
    (Gamma : ℝ) : ℝ :=
  if Gamma ≤ 1 / 8 then 3 * Gamma
  else if Gamma ≤ Gamma0 then C05 Gamma
  else if Gamma ≤ gI then valueI Gamma
  else if Gamma ≤ gII then valueII Gamma
  else if Gamma ≤ gIII then valueIII Gamma
  else if Gamma ≤ 5 - 2 * Real.sqrt 5 then valueIV Gamma
  else if Gamma ≤ 19 / 9 then valueV Gamma
  else if Gamma ≤ 3 then valueVI Gamma
  else 2

end ProfileControl

end

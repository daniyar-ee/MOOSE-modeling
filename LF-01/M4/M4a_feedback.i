# M4a LF-01 sensitivity run. This 30 MWth model is illustrative.
# Ortensi et al. INL/RPT-24-77914 (2024), Tables 11 and 12.
# Fuel: -6.8 pcm/K over 1000-1200 K with graphite at 1000 K.
# Graphite: +0.4 pcm/K over 1000-1200 K with fuel at 1200 K.
# These are interval coefficients, not a calibrated operating point.
# Source: https://inldigitallibrary.inl.gov/content/uploads/50/2026/04/Sort_107118.pdf
# rho_pcm = -6.8*dTf + 0.4*dTm. Residual includes -rho/Lambda.
# Lambda = 1e-4 s, 1 pcm = 1e-5, so use +0.68*dTf - 0.04*dTm.
# M3 kinetics and thermal parameters retained to isolate feedback.
# dTf, dTm, dTh are changes in K from separate nominal temperatures.
# Each heat capacity 10 MJ/K. Conductances 1 and 0.5 MW/K.
# Prescribed removal 3*demand MW.
# Each ci normalized to its initial equilibrium concentration.
[Mesh]
  type = GeneratedMesh
  dim = 1
  nx = 1
[]
[Functions]
  [electrical_demand]
    type = PiecewiseLinear
    x = '0 60 300 600 840 3600'
    y = '10 10 8 8 10 10'
  []
[]
[Postprocessors]
  [demand]
    type = FunctionValuePostprocessor
    function = electrical_demand
    execute_on = 'INITIAL TIMESTEP_BEGIN TIMESTEP_END'
  []
[]
[Variables]
  [power]
    family = SCALAR
    order = FIRST
    initial_condition = 1
  []
  [c1]
    family = SCALAR
    order = FIRST
    initial_condition = 1
  []
  [c2]
    family = SCALAR
    order = FIRST
    initial_condition = 1
  []
  [c3]
    family = SCALAR
    order = FIRST
    initial_condition = 1
  []
  [c4]
    family = SCALAR
    order = FIRST
    initial_condition = 1
  []
  [c5]
    family = SCALAR
    order = FIRST
    initial_condition = 1
  []
  [c6]
    family = SCALAR
    order = FIRST
    initial_condition = 1
  []
  [dTf]
    family = SCALAR
    order = FIRST
    initial_condition = 0
  []
  [dTm]
    family = SCALAR
    order = FIRST
    initial_condition = 0
  []
  [dTh]
    family = SCALAR
    order = FIRST
    initial_condition = 0
  []
[]
[ScalarKernels]
  [dt_power]
    type = ODETimeDerivative
    variable = power
  []
  [eq_power]
    type = ParsedODEKernel
    variable = power
    coupled_variables = 'c1 c2 c3 c4 c5 c6 dTf dTm'
    expression = '(65.02+0.68*dTf-0.04*dTm)*power - 2.15*c1 - 14.24*c2 - 12.74*c3 - 25.68*c4 - 7.48*c5 - 2.73*c6'
  []
  [dt_c1]
    type = ODETimeDerivative
    variable = c1
  []
  [eq_c1]
    type = ParsedODEKernel
    variable = c1
    coupled_variables = 'power'
    expression = '0.0124*(c1-power)'
  []
  [dt_c2]
    type = ODETimeDerivative
    variable = c2
  []
  [eq_c2]
    type = ParsedODEKernel
    variable = c2
    coupled_variables = 'power'
    expression = '0.0305*(c2-power)'
  []
  [dt_c3]
    type = ODETimeDerivative
    variable = c3
  []
  [eq_c3]
    type = ParsedODEKernel
    variable = c3
    coupled_variables = 'power'
    expression = '0.111*(c3-power)'
  []
  [dt_c4]
    type = ODETimeDerivative
    variable = c4
  []
  [eq_c4]
    type = ParsedODEKernel
    variable = c4
    coupled_variables = 'power'
    expression = '0.301*(c4-power)'
  []
  [dt_c5]
    type = ODETimeDerivative
    variable = c5
  []
  [eq_c5]
    type = ParsedODEKernel
    variable = c5
    coupled_variables = 'power'
    expression = '1.14*(c5-power)'
  []
  [dt_c6]
    type = ODETimeDerivative
    variable = c6
  []
  [eq_c6]
    type = ParsedODEKernel
    variable = c6
    coupled_variables = 'power'
    expression = '3.01*(c6-power)'
  []
  [dt_dTf]
    type = ODETimeDerivative
    variable = dTf
  []
  [eq_dTf]
    type = ParsedODEKernel
    variable = dTf
    coupled_variables = 'power dTm'
    expression = '((dTf-dTm)-30*(power-1))/10'
  []
  [dt_dTm]
    type = ODETimeDerivative
    variable = dTm
  []
  [eq_dTm]
    type = ParsedODEKernel
    variable = dTm
    coupled_variables = 'dTf dTh'
    expression = '(0.5*(dTm-dTh)-(dTf-dTm))/10'
  []
  [dt_dTh]
    type = ODETimeDerivative
    variable = dTh
  []
  [eq_dTh]
    type = ParsedODEKernel
    variable = dTh
    coupled_variables = 'dTm'
    expression = '(3*demand-30-0.5*(dTm-dTh))/10'
    postprocessors = demand
  []
[]
[Preconditioning]
  [smp]
    type = SMP
    full = true
  []
[]
[Executioner]
  type = Transient
  solve_type = NEWTON
  scheme = implicit-euler
  petsc_options_iname = '-ksp_type -pc_type'
  petsc_options_value = 'preonly lu'
  dt = 0.1
  end_time = 3600
  nl_abs_tol = 1e-12
  nl_rel_tol = 1e-9
[]
[Outputs]
  csv = true
  file_base = M4a_feedback
[]

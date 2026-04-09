import numpy as np

def calculo_masa_abba(m_cr, u_cr, 
                      rho_t, u_rho_t, deriva_r, rho_a1,
                      rho_r, u_rho_r,
                      rho_a, u_rho_a,
                      d, Ecc,
                      mediciones):
    """
    Calcula masa convencional e incertidumbre por Monte Carlo (método ABBA).
    
    Parámetros:
        m_cr, u_cr       : masa patrón e incertidumbre estándar (kg)
        rho_t, u_rho_t   : densidad del DUT e incertidumbre (kg/m³)
        deriva_r         : deriva del patrón (kg) - semiancho de distribución rectangular
        rho_a1           : densidad del aire en calibración del patrón (kg/m³) - no usado en modelo actual
        rho_r, u_rho_r   : densidad del patrón e incertidumbre (kg/m³)
        rho_a, u_rho_a   : densidad del aire e incertidumbre (kg/m³)
        d, Ecc           : resolución y excentricidad del comparador (kg)
        mediciones       : lista de ciclos [A1, B1, B2, A2] (en kg)
        N_MC             : número de iteraciones de Monte Carlo (por defecto 100000)
    
    Devuelve:
        m_ct, u_m_ct     : masa convencional e incertidumbre combinada (kg) [Monte Carlo]
        u_w, u_m_cr, u_der_cr, u_cb, u_d, u_E  : componentes analíticas (solo referencia)
    """
    N_MC=100000 # numero de simulaciones para montecarlo
    
    rho_0 = 1.2          # densidad del aire convencional (kg/m³)
    n_ciclos = len(mediciones)
    if n_ciclos == 0:
        return None, None, None, None, None, None, None, None

    # ---- 1. Calcular diferencias ΔI de cada ciclo ----
    delta_I_list = []
    for ciclo in mediciones:
        A1, B1, B2, A2 = ciclo
        delta_I = (B1 + B2 - A1 - A2) / 2.0
        delta_I_list.append(delta_I)
    delta_I = np.array(delta_I_list)
    mean_delta_I = np.mean(delta_I)
    std_delta_I  = np.std(delta_I, ddof=1)          # desviación estándar experimental
    se_delta_I   = std_delta_I / np.sqrt(n_ciclos)  # error estándar de la media


    # ---- 3. Simulación Monte Carlo ----
    #    Muestras de cada variable de entrada
    #    - m_cr: normal + deriva uniforme
    m_cr_samples = np.random.normal(m_cr, u_cr, N_MC) + np.random.uniform(-deriva_r, deriva_r, N_MC)
    rho_t_samples = np.random.normal(rho_t, u_rho_t, N_MC)
    rho_r_samples = np.random.normal(rho_r, u_rho_r, N_MC)
    rho_a_samples = np.random.normal(rho_a, u_rho_a, N_MC)
    delta_I_mean_samples = np.random.normal(mean_delta_I, std_delta_I, N_MC)

    #    Modelo: m_ct = m_cr * (1 + (ρ_a-ρ_0)*(1/ρ_t - 1/ρ_r)) + ΔĪ
    term = 1 + (rho_a_samples - rho_0) * (1/rho_t_samples - 1/rho_r_samples)
    mass_samples = m_cr_samples * term + delta_I_mean_samples

    #    Resultados de Monte Carlo
    m_ct = np.mean(mass_samples)
    u_m_ct = np.std(mass_samples)

    # ---- 4. Devolver resultados ----
    #    (m_ct, u_m_ct son los valores de Monte Carlo; las componentes son analíticas)
    return m_ct, u_m_ct, m_cr, u_cr, rho_a, u_rho_a, rho_t, u_rho_t, rho_r, u_rho_r
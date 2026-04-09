import numpy as np

def calculo_masa_abba(m_cr, u_cr, 
                          rho_t, u_rho_t,  deriva_r, rho_a1,
                          rho_r, u_rho_r,
                          rho_a, u_rho_a,
                          d, Ecc,
                          mediciones):
    """
    Calcula masa convencional e incertidumbre por Monte Carlo usando el método ABBA.
    
    Parámetros:
        m_cr, u_cr       : masa patrón e incertidumbre estándar (kg)
        rho_t, u_rho_t   : densidad del DUT e incertidumbre (kg/m³)
        rho_r, u_rho_r   : densidad del patrón e incertidumbre (kg/m³)
        rho_a, u_rho_a   : densidad del aire e incertidumbre (kg/m3)
        d, Ecc,          : Valores de division y excentricidad del comparador (kg)   
        mediciones       : lista de ciclos, cada ciclo es [A1, B1, B2, A2]
                           (todas en las mismas unidades, preferiblemente kg)

    Devuelve:
        m_ct, u_m_ct : masa convencional e icertidumbre (kg)
    """
    rho_0=1.2 #densidad del aire convencional 1.2 kg/m3
    n_ciclos = len(mediciones)
    if n_ciclos == 0:
        return None, None

    C_c=(rho_a-rho_0)*((1/rho_t)-(1/rho_r)) #factor de correccion  para las diferencias
    # ---- 1. Calcular diferencias observadas ΔI_i y su desviación estándar ----
    delta_mc_obs = []
    for ciclo in mediciones:
        A1, B1, B2, A2 = ciclo
        delta_I = (B1 + B2 - A1 - A2) / 2.0
        delta_mc_obs.append(delta_I+m_cr*C_c)
    
    delta_mc = np.array(delta_mc_obs)

    delta_mc_mean=np.mean(delta_mc)

    m_ct=m_cr+delta_mc_mean # aca ya se tiene la masa convencional en kg

    #***CALCULO DE LA INCERTIDUMBRE DE MEDICION ***************************

    #***1. Incertidumbre debida al proceso de pesaje **********************
    u_w=np.std(delta_mc)/np.sqrt(n_ciclos)

    #***2. Incertidumbre de la pesa de referencia **********************
    u_m_cr=u_cr
    
    #***3. Incertidumbre debira a la deriva pesa de referencia **********************
    u_der_cr=deriva_r/np.sqrt(3)

    #***4. Incertidumbre de la correccion por empuje del aire **********************
    u_cb=np.sqrt((m_cr*u_rho_a*((rho_r-rho_t)/(rho_t*rho_r)))**2+(m_cr*(rho_a-rho_0)*u_rho_t/(rho_t**2))**2+(m_cr*(rho_a-rho_0)*u_rho_r/(rho_r**2))**2)
    #u_cb=np.sqrt((m_cr*u_rho_a*((rho_r-rho_t)/(rho_t*rho_r)))**2+(m_cr*(rho_a-rho_0)*u_rho_t/(rho_t**2))**2+m_cr**2*(rho_a-rho_0)*((rho_a-rho_0)-2*(rho_a1-rho_0))*u_rho_r**2/(rho_r**4))
    #u_cb=np.sqrt((m_cr*u_rho_a*((rho_r-rho_t)/(rho_t*rho_r)))**2+(m_cr*(rho_a-rho_0)*u_rho_t/(rho_t**2))**2+m_cr**2*(rho_a-rho_0)*((rho_a-rho_0)-2*np.abs(rho_a1-rho_0))*u_rho_r**2/(rho_r**4))
    
    #***5. Incertidumbre debida a la resolucion del instrumento para pesar **********************
    u_d=(d/np.sqrt(12))*np.sqrt(2)

    #***6. Incertidumbre debida a la excentricidad del instrumento para pesar **********************
    u_E=Ecc/np.sqrt(12) #se debe corregir, pero se considera 0 inicialmente

    #***6. Incertidumbre debida al magnetismo en la pesa (se considera 0) **********************


    u_m_ct=np.sqrt(u_w**2+u_m_cr**2+u_cb**2+u_d**2+u_E**2+u_der_cr**2)

    
    return m_ct, u_m_ct, u_w, u_m_cr, u_der_cr, u_cb, u_d, u_E
def fitzpatrick_weight(f_type):
    mapping = {
        1: 1.30,
        2: 1.20,
        3: 1.10,
        4: 1.00,
        5: 0.90,
        6: 0.80
    }
    return mapping.get(f_type, 1.0) / 1.30


def calculate_final_risk(p_img, p_tab, f_norm):
    # Weighted Average
    # Increase image weight slightly to 0.6
    risk = (0.6 * p_img) + (0.3 * p_tab) + (0.1 * f_norm)
    
    # MEDICAL SAFETY OVERRIDE:
    # In medical contexts, even a 30-40% chance of Melanoma is critical.
    # We should not let "benign" classes or low clinical risk suppress it.
    
    if p_img > 0.20: # If more than 20% probability of cancer (Very sensitive)
        current_risk_floor = 0.8 # Minimum "High Risk"
        risk = max(risk, current_risk_floor, p_img)
        
    if p_img > 0.6: # If strong confidence
        risk = max(risk, 0.9, p_img) # Force Critical Risk
        
    return min(1.0, max(0.0, risk))

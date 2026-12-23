import csv
import matplotlib.pyplot as plt

LARGO = 20.0           
ANCHO = 10.0             
N_LINEAS = 10           
SEP_GOTERO = 0.30      
Q_GOTERO = 1.6        
L_PRINCIPAL = 10.0       
D_PRINCIPAL = 0.029     
D_LATERAL = 0.0136       

ET0 = 3.5               
KC = 1.1                
EFICIENCIA = 0.90
CAPACIDAD = 60.0        
UMBRAL = 0.65 * CAPACIDAD
DIAS = 30

def perdida_hazen(q_m3s, largo, diametro, c=150):
    """Perdida de carga (m) con la formula de Hazen-Williams."""
    return 10.67 * largo * q_m3s**1.852 / (c**1.852 * diametro**4.87)

def disenar():
    area = LARGO * ANCHO
    goteros = int(LARGO / SEP_GOTERO) * N_LINEAS
    caudal = goteros * Q_GOTERO                      
    q_total = caudal / 1000 / 3600                 
    hf_principal = perdida_hazen(q_total, L_PRINCIPAL, D_PRINCIPAL)
    hf_lateral = 0.36 * perdida_hazen(q_total / N_LINEAS, LARGO, D_LATERAL)
    print(f"Area: {area:.0f} m2 | Goteros: {goteros}")
    print(f"Caudal total: {caudal:.0f} L/h")
    print(f"Perdida en principal: {hf_principal:.3f} m | en lateral: {hf_lateral:.3f} m")
    return area, caudal


def simular(automatico, lluvias, area):
    """Balance de agua del suelo, dia por dia."""
    humedad = CAPACIDAD * 0.8
    filas, agua_total, dias_estres = [], 0.0, 0
    consumo = ET0 * KC
    for dia, lluvia in enumerate(lluvias, start=1):
        humedad = min(CAPACIDAD, humedad + lluvia) - consumo
        riego = 0.0                               
        if automatico:
            if humedad < UMBRAL:                     
                riego = CAPACIDAD * 0.85 - humedad
        else:
            riego = consumo                      
        humedad = max(0.0, min(CAPACIDAD, humedad + riego))
        litros = riego * area / EFICIENCIA         
        agua_total += litros
        dias_estres += humedad < CAPACIDAD * 0.5
        filas.append([dia, round(lluvia, 1), round(humedad, 1), round(litros)])
    return filas, agua_total, dias_estres


def main():
    area, caudal = disenar()
    lluvias = [0.0] * DIAS                        

    plt.figure(figsize=(9, 4.5))
    for nombre, auto in (("manual", False), ("automatico", True)):
        filas, agua, estres = simular(auto, lluvias, area)
        print(f"{nombre}: {agua:.0f} L en {DIAS} dias | {agua / caudal:.1f} h de riego "
              f"| dias con estres: {estres}")
        with open(f"riego_{nombre}.csv", "w", newline="") as f:
            escritor = csv.writer(f)
            escritor.writerow(["dia", "lluvia_mm", "humedad_mm", "riego_L"])
            escritor.writerows(filas)
        plt.plot([x[0] for x in filas], [x[2] for x in filas], label=nombre)

    plt.axhline(UMBRAL, linestyle="--", color="gray", label="umbral de riego")
    plt.xlabel("Dia")
    plt.ylabel("Humedad del suelo (mm)")
    plt.title("Riego manual vs automatico")
    plt.legend()
    plt.tight_layout()
    plt.savefig("comparacion.png", dpi=150)
    plt.show()

if __name__ == "__main__":
    main()
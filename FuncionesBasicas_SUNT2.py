# FUNCION QUE REALIZA EL PROCESAMIENTO NECESARIO DEL ESPECTRO
# EL PARAMETRO TERMOMETRICO, INTENSIDADES INTEGRADAS Y CORRECCION DE LA LINEA DE BASE 
from seabreeze.spectrometers import Spectrometer
import matplotlib.pyplot as plt
import matplotlib.animation as anim
import numpy as np
import pandas as pd
import time
from tqdm import tqdm
from matplotlib import pyplot as plt
import serial
import os
import winsound
from IPython.display import clear_output

### LIST OF FUCTIONS FOR CALCULATION AND MATHEMATICAL OPERATIONS

def calc_delta(spectrum):
    wl, ints = spectrum
    start1 = 510
    end1 = 534
    start1_idx = np.argmax(wl > start1)
    end1_idx = np.argmax(wl > end1)
    start2 = 534
    end2 = 555
    start2_idx = np.argmax(wl > start2)
    end2_idx = np.argmax(wl > end2)
    A1 = np.trapezoid(ints[start1_idx:end1_idx], x=wl[start1_idx:end1_idx])
    A2 = np.trapezoid(ints[start2_idx:end2_idx], x=wl[start2_idx:end2_idx])
    return A1/A2

def calc_delta_win_wend(spectrum,start1,end1,start2,end2):
    wl, ints = spectrum
    start1 = start1
    end1 = end1
    start1_idx = np.argmax(wl > start1)
    end1_idx = np.argmax(wl > end1)
    start2 = start2
    end2 = end2
    start2_idx = np.argmax(wl > start2)
    end2_idx = np.argmax(wl > end2)
    A1 = np.trapezoid(ints[start1_idx:end1_idx], x=wl[start1_idx:end1_idx])
    A2 = np.trapezoid(ints[start2_idx:end2_idx], x=wl[start2_idx:end2_idx])
    return A1/A2

def calc_I(spectrum):
    wl, ints = spectrum
    start = 515
    end = 554
    start_idx = np.argmax(wl > start)
    end_idx = np.argmax(wl > end)
    return np.trapezoid(ints[start_idx:end_idx], x=wl[start_idx:end_idx])

def calc_I_win_wend(spectrum,win,wend):
    wl, ints = spectrum
    start_idx = np.argmax(wl > win)
    end_idx = np.argmax(wl > wend)
    return np.trapezoid(ints[start_idx:end_idx], x=wl[start_idx:end_idx])

def datanum(wl):
    inde3=-243.86831+1.22571*wl+5.16497E-5*wl**2+2.01858E-8*wl**3
    datanum=int(inde3)
    return(datanum)
    
def baseline_correction(data):
    ## LOS INTERVALOS DEPENDEN DE CUÁL ES EL ESPECTRO DE EMISIÓN. PARA CADA IÓN CORRESPONDE UN INTERVALO DISTINTO: Se puede calcular el intervalo sabiendo que 1-->wl=197.975 y 1044 -->993.01
# Usando la función datanum(wl)    
    #PARA TULIO:
    #baseline_wl = np.concatenate((data[0][400:460], data[0][600:800], data[0][1000:1240]))
    #baseline_ints = np.concatenate((data[1][400:460], data[1][600:800], data[1][1000:1240]))
    
    #PARA ERBIO:
    baseline_wl = np.concatenate((data[0][164:240], data[0][470:550], data[0][670:760]))
    baseline_ints = np.concatenate((data[1][164:240], data[1][470:550], data[1][670:760]))
    slope, intercept = np.polyfit(baseline_wl, baseline_ints, 1)

    return np.array([data[0], data[1] - data[0]*slope - intercept])

def beep():
    duration = 3  # seconds
    freq = 440  # Hz
    os.system('play -nq -t alsa synth {} sine {}'.format(duration, freq))     

def maxi(lst,pos): # Da la lista de los elementos en una posición pos dentro de un vector
    return [item[pos] for item in lst]

def Extract(lst,p):
    return [item[p] for item in lst]
#------------------------------------------------------------------------

# LIST OF FUNCTIONS FOR MEASURING WITH THE SPECTROMETER

def takeSpecRaw(tinteg):
    spec = Spectrometer.from_first_available()
    spec.integration_time_micros(tinteg)
    wl, inten = spec.spectrum()
    plt.plot(wl, inten)
    plt.xlim(500,700)
    plt.ylim(1000,2500)
    #plt.autoscale(True)
    plt.show()
    spec.close()
    
def takeSpec(tinteg):
    spec = Spectrometer.from_first_available()
    spec.integration_time_micros(tinteg)
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
    wl, ints = spec.spectrum()
    #spectrum = spec.spectrum()
    #spectrum[1] = spectrum[1] - bg_ints      # SE RESTA EL RUIDO DE FONDO 
    ints=ints-bg_ints
    #spectrum = baseline_correction(spectrum)
    plt.plot(wl,ints)
    #plt.plot(wl, ints)
    plt.xlim(500,700)
    #plt.ylim(1000,2500)
    plt.autoscale(True)
    plt.show()
    spec.close()
    
def take_N_Specs(tinteg,N,directorio):
    data = []
    exp_name = input("Ingrese nombre del experimento: ")
    #directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    os.mkdir(directorio + exp_name)    
    os.mkdir(directorio + exp_name + "\Espectros")
    spec = Spectrometer.from_first_available()
    spec.integration_time_micros(tinteg*1e6)
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
    time.sleep(2)
    for i in tqdm(range(N)):
        spectrum = spec.spectrum()
        spectrum[1] = spectrum[1] - bg_ints      # SE RESTA EL RUIDO DE FONDO 
        #spectrum = baseline_correction(spectrum) # SE CORRIGE LA LINEA DE BASE EN EL ESPECTRO
        data.append(spectrum)
        np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
        np.savetxt(directorio + exp_name + "\Espectros\\wavelengths.csv", np.array(data)[0,0,:])   
    
        wl= spectrum[0]
        ints=spectrum[1]
        plt.plot(wl,ints)
        #plt.plot(wl, ints)
        # Find the maximum value within the sublist
        max_value = max(ints[300:500])
        plt.xlim(500,700)
        plt.ylim(-100,max_value*1.5)
        #plt.autoscale(True)
    plt.show()
    spec.close()


def take_Spec_N_avg(tinteg,N,directorio):
    exp_name = input("Ingrese nombre del experimento: ")
    #directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    os.mkdir(directorio + exp_name)    
    
    spec = Spectrometer.from_first_available() # inicializa espetrometro
    t_int=tinteg*1e6
    spec.integration_time_micros(t_int)
    total=np.zeros(1044)
    N=5 #Nro de repeticiones
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
    time.sleep(2)
    for i in tqdm(range(N)):
        testspec=spec.spectrum()
        testspec[1]=testspec[1]-bg_ints
        total=total+testspec[1]
        total=total/N
    
    np.savetxt(directorio + exp_name + "\\raw_spectrum.csv", total)
    np.savetxt(directorio + exp_name + "\\wavelengths.csv", testspec[0]) 
    wl= testspec[0]
    ints=total
    plt.plot(wl,ints)
    #plt.plot(wl, ints)
    # Find the maximum value within the sublist
    max_value = max(ints[300:500])
    plt.xlim(500,700)
    plt.ylim(-100,max_value*1.5)
    #plt.autoscale(True)
    plt.show()
    spec.close()

def take_Spec_N_avg_pio(tinteg,N,directorio):
    exp_name = input("Ingrese nombre del experimento: ")
    #directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    os.mkdir(directorio + exp_name)    
    
    spec = Spectrometer.from_first_available() # inicializa espetrometro
    t_int=tinteg*1e6
    spec.integration_time_micros(t_int)
    total=np.zeros(1044)
    N=5 #Nro de repeticiones
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
    time.sleep(2)
    for i in tqdm(range(N)):
        testspec=spec.spectrum()
        testspec[1]=testspec[1]-bg_ints
        total=total+testspec[1]
        total=total/N
    
    np.savetxt(directorio + exp_name + "\\raw_spectrum.csv", total)
    np.savetxt(directorio + exp_name + "\\wavelengths.csv", testspec[0]) 
    wl= testspec[0]
    ints=total
    plt.plot(wl,ints)
    #plt.plot(wl, ints)
    # Find the maximum value within the sublist
    max_value = max(ints[300:500])
    plt.xlim(500,700)
    plt.ylim(-100,max_value*1.5)
    #plt.autoscale(True)
    plt.show()
    spec.close()

#FUNCIÓN PARA LEER DELTA EN UN PUNTO FIJO
def readDeltaIntens(tinteg,skiptime): #Tiempo de integración de la adquisició, tiempo de espera entre lecturas
    from IPython.display import clear_output
    clear_output(wait=True)
    #s = serial.Serial('COM4',115200)
    spec = Spectrometer.from_first_available()
    t=tinteg*1e6
    spec.integration_time_micros(t)
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
   # print("Tiempo estimado: "+str(tiempoMed) + " segundos // " +str(tiempoMedMin) +" minutos.")
    # Wake up grbl
    #s.write("\r\n\r\n".encode())
    time.sleep(1)   # Wait for grbl to initialize 
    #s.flushInput()  # Flush startup text in serial input
    #Setea el la posición inicial como el punto (0,0):home 
    #setZero='G92X0Y0F200\r\n'
    #s.write(setZero.encode())
    # Espera para calentar en un spot
    #time.sleep(3)
    t0=time.time()
    t=t0
    while True:
        winsound.Beep(523, 200)
        t=time.time()-t0
        spectrum = spec.spectrum()
        spectrum[1] = spectrum[1] - bg_ints      # SE RESTA EL RUIDO DE FONDO 
        spectrum = baseline_correction(spectrum) # SE CORRIGE LA LINEA DE BASE EN 
        Delta=calc_delta(spectrum)
        Intens=calc_I(spectrum)
        print("Time: "+str(t)+"  Delta: "+str(Delta)+"  Intensidad: "+str(Intens))
        time.sleep(skiptime)
        clear_output(wait=True)

def readDeltaIntens2(tinteg,skiptime): #Tiempo de integración de la adquisició, tiempo de espera entre lecturas
    from IPython.display import clear_output
    clear_output(wait=True)
    #s = serial.Serial('COM4',115200)
    spec = Spectrometer.from_first_available()
    t=tinteg*1e6
    spec.integration_time_micros(t)
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
   # print("Tiempo estimado: "+str(tiempoMed) + " segundos // " +str(tiempoMedMin) +" minutos.")
    # Wake up grbl
    #s.write("\r\n\r\n".encode())
    time.sleep(1)   # Wait for grbl to initialize 
    #s.flushInput()  # Flush startup text in serial input
    #Setea el la posición inicial como el punto (0,0):home 
    #setZero='G92X0Y0F200\r\n'
    #s.write(setZero.encode())
    # Espera para calentar en un spot
    #time.sleep(3)
    t0=time.time()
    t=t0
    while True:
        try:
            winsound.Beep(523, 200)
            t=time.time()-t0
            spectrum = spec.spectrum()
            spectrum[1] = spectrum[1] - bg_ints      # SE RESTA EL RUIDO DE FONDO 
            spectrum = baseline_correction(spectrum) # SE CORRIGE LA LINEA DE BASE EN 
            Delta=calc_delta(spectrum)
            Intens=calc_I(spectrum)
            print("Time: "+str(t)+"  Delta: "+str(Delta)+"  Intensidad: "+str(Intens))
            time.sleep(skiptime)
            clear_output(wait=True)
            
        except KeyboardInterrupt:
        # Close the serial connection when interrupted
            print("Programa interrumpido")
            time.sleep(1)
            spec.close()
            break
            
def readDeltaI(tinteg,skiptime,total_time,notas,directorio): #Tiempo de integración de la adquisició, tiempo de espera entre lecturas
    from IPython.display import clear_output
    #s = serial.Serial('COM4',115200)
    spec = Spectrometer.from_first_available()
    exp_name = input("Ingrese nombre del experimento: ")
    # CREA CARPETA PARA EL EXPERIMENTO
    #directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    os.mkdir(directorio + exp_name)    
    os.mkdir(directorio + exp_name + "\Espectros")
##  SCRIPT PARA ESCRIBIR NOTAS.TXT
    # Change the current working directory to the specified directory
    os.chdir(directorio + exp_name)
    #print(os.getcwd())
    newdir=os.getcwd()
    #print(newdir)
    filename = "Notas_del_exp.txt"
    with open(filename, "w") as file:
        file.write(notas)
        
    data = []
    time_list=[]
    Delta_list = []
    I_list = []
       
    spec.integration_time_micros(tinteg*1e6)
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
    time.sleep(1)   # Wait for grbl to initialize 
    t0=time.time()
    t=t0
    while True:
        #winsound.Beep(523, 200)
        spectrum = spec.spectrum()
        t=time.time()-t0
        time_list.append(t)
        spectrum[1] = spectrum[1] - bg_ints      # SE RESTA EL RUIDO DE FONDO 
        spectrum = baseline_correction(spectrum) # SE CORRIGE LA LINEA DE BASE EN 
        data.append(spectrum)
        np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
        np.savetxt(directorio + exp_name + "\Espectros\\wavelengths.csv", np.array(data)[0,0,:])
        Delta = calc_delta(spectrum)
        Delta_list.append(Delta)
        Intens= calc_I(spectrum)
        I_list.append(Intens)
        np.savetxt(directorio + exp_name+ "\\time_list.csv", np.array(time_list))
        np.savetxt(directorio + exp_name+ "\\I_list.csv", np.array(I_list))
        np.savetxt(directorio + exp_name+ "\\Delta_list.csv", np.array(Delta_list))
        print("Time: "+str(t)+"  Delta: "+str(Delta)+"  Intensidad: "+str(Intens))
        time.sleep(skiptime)
        clear_output(wait=True)
        
        if t>total_time:
#            for i, value in enumerate(I_list):
#                if value > 500:
#                    cut=i
#                    break
                      
            plt.figure(figsize=(10, 4))  # Adjust figure size as needed
            plt.subplot(1, 2, 1)  # 1 row, 2 columns, subplot 1
            plt.plot(time_list, I_list)
            plt.xlabel('Time')
            plt.ylabel('Intensity')
            plt.title('Intensity')

            plt.subplot(1, 2, 2)  # 1 row, 2 columns, subplot 2
            plt.plot(time_list, Delta_list)
            plt.xlabel('Time')
            plt.ylabel('Delta')
            plt.title('Delta')
            
            plt.tight_layout()
            plt.show()
            
            # Assuming you want to close the figure afterwards
            plt.close()
            spec.close()
            winsound.Beep(523, 500)
            break
#--------------------------------------------------

#--------------------------------------------------------------------------
def plotScan(path):
    df = pd.DataFrame.from_dict({'x' : Extract(path,0),
                             'y' : Extract(path,1)})
    x = df['x'].values
    y = df['y'].values

    u = np.diff(x)
    v = np.diff(y)
    pos_x = x[:-1] + u/2
    pos_y = y[:-1] + v/2
    norm = np.sqrt(u**2+v**2) 

    fig, ax = plt.subplots()
    ax.plot(x,y, marker="o")
    ax.quiver(pos_x, pos_y, u/norm, v/norm, angles="xy", zorder=5, pivot="mid")
    plt.show()
    
#------------------------------------------------------------------------
# LIST OF FUNCTIONS FOR OPERATION OF THE MOTORS

def openPort(com):
    global s
    s=serial.Serial(com,115200)
    
def closePort():
    #global s
    s.close()

def moveX(N): # Se desplaza N pasos (positivo o negativo) en la dir. X
    global s
    #s=serial.Serial(str('COM4'),115200)
    #global ncX
    #ncX=ncX+N
    #return(ncX)
    #openPort()
    gcx='G21G91X'+str(N)+'\r\n'
    s.write(gcx.encode())
    #s.close()
    #closePort()
    
def moveY(N): # Se desplaza N pasos (positivo o negativo) en la dir. Y
    #global ncY
    #ncY=ncY+N
    #return(ncY)
    #s=serial.Serial('COM4',115200)
    gcy='G21G91Y'+str(N)+'F200\r\n'
    s.write(gcy.encode())
    #s.close()
    
def moveZ(N): # Se desplaza N pasos (positivo o negativo) en la dir. Y
    #global ncY
    #ncY=ncY+N
    #return(ncY)
    #s=serial.Serial('COM6',115200)
    gcz='G21G91Z'+str(N)+'F200\r\n'
    s.write(gcz.encode())
    #s.close()    
   
  
def moveAngle(tita,stepmode): # Se desplaza N pasos (positivo o negativo) en la dir. Y
    #global ncY
    #ncY=ncY+N
    #return(ncY)
    #s=serial.Serial('COM6',115200)
    N=int(tita*200/(360*stepmode))
    gcang='G21G91Z'+str(N)+'F200\r\n'
    s.write(gcang.encode())
    #s.close()   
    
def setZeroAngle():
    #s=serial.Serial('COM4',115200)
    setZeroAngle='G92Z0F200\r\n'
    s.write(setZeroAngle.encode())    
    #s.close() 
    
def moveToAngle(tita,stepmode):
    global currentAng
    #time.sleep(2)
    posZ=int(tita*200/(360*stepmode))
    moveAng='G53Z'+str(posZ)+'\r\n'
    s.write(moveAng.encode())
    #s.write(movePosY.encode())
    currentAng=tita
    return(currentAng)

def setZero():
    #s=serial.Serial('COM4',115200)
    setZero='G92X0Y0F200\r\n'
    s.write(setZero.encode())    
    #s.close()
    
def moveTo(posX,posY):
    global currentpos
    #time.sleep(2)
    movePos='G53X'+str(posX)+'Y'+str(posY)+'\r\n'
    #movePosY='G1Y'+str(posY)+'\r\n'
    s.write(movePos.encode())
    #s.write(movePosY.encode())
    currentpos=posX,posY
    return(currentpos)

def printScan(pnts):
    for i in range(len(pnts)):
        print('G53X'+str(pnts[i][0])+'Y'+str(pnts[i][1])+'\r\n')
        
def runScanMot(port,pnts,delay): #Ejecuta solamente el movimiento de los motores. Sin adquisición.
    s = serial.Serial(port,115200)
    setZero='G92X0Y0F200\r\n'
    s.write(setZero.encode())
    AntiDrift_Bck='G53X-10Y-10\r\n'
    s.write(AntiDrift_Bck.encode())
    time.sleep(1)
    AntiDrift_Fwd='G53X10Y10\r\n'
    s.write(AntiDrift_Fwd.encode())
    winsound.Beep(523, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    winsound.Beep(783, 500)
    time.sleep(0.2)
    for i in tqdm(range(len(pnts)),desc="Avance del barrido: "):
        # COMIENZA EL BARRIDO desde la posición inicial
        movePos='G53X'+str(pnts[i][0])+'Y'+str(pnts[i][1])+'\r\n'
        s.write(movePos.encode())
        #print("Punto Nro: "+str(i+1)+" de "+str(len(pnts)), end="\r")
        time.sleep(delay)
    winsound.Beep(523, 500)
    time.sleep(0.2)
    winsound.Beep(783, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
        #Regresa a la posición inicial
    print("Retornando a posición original")
    returnZero='G53X'+str(pnts[0][0])+'Y'+str(pnts[0][1])+'\r\n'
    s.write(returnZero.encode())
    s.close()

    
### FUNCTIONS TO READ THE SENSORBOX

def read_sensor_box(port, baud_rate):
    # Read and discard the first line
    ser = serial.Serial(port, baud_rate)
    ser.readline()
    ser.readline()
    ser.readline()
    # Read a line from the serial port
    line = ser.readline().decode("utf-8").strip()

    try:
        # Split the line into a list of numbers
        data = list(map(float, line.split(" ")))

        if len(data) == 6:
            # Assign each value to a variable
            RTD_T, DHT22_T, DHT22_H, Luz, X_move, Y_move = data

            # Print the values
            print("RTD_T:", RTD_T)
            print("DHT22_T:", DHT22_T)
            print("DHT22_H:", DHT22_H)
            print("Luz:", Luz)
            print("X_move:", X_move)
            print("Y_move:", Y_move)
            print("----------------")
        else:
            print("Invalid data format. Skipping line:", line)

    except ValueError:
        print("Error parsing data. Skipping line:", line)
    ser.close()
    
    
### FUNCTIONS TO MAKE SCANS (MOTORS+SPECTROMETER)    
    
def runScan(pnts,delay,integ_time,notas):
    #%%time
    s = serial.Serial('COM4',115200)
    spec = Spectrometer.from_first_available()
    exp_name = input("Ingrese nombre del experimento: ")
    # CREA CARPETA PARA EL EXPERIMENTO
    directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    os.mkdir(directorio + exp_name)    
    os.mkdir(directorio + exp_name + "\Espectros")
    
##  SCRIPT PARA ESCRIBIR NOTAS.TXT
    # Change the current working directory to the specified directory
    os.chdir(directorio + exp_name)
    #print(os.getcwd())
    newdir=os.getcwd()
    #print(newdir)

    filename = "Notas_del_exp.txt"
    with open(filename, "w") as file:
        file.write(notas)
## TERMINA SCRIPT PARA ESCRIBIR NOTAS.TXT
# DA UNA IMAGEN TERMICA Y DE INTENSIDADES DE DIMENSIONES steps_x POR steps_y
#    integ_time = 1e6 # TIEMPO DE INTEGRACION EN MICROSEGUNDOS
#    delay = .3       # TIEMPO DE ESPERA ANTES DE MEDIR AL LLEGAR A LA POSICION (SEGUNDOS)
    t=integ_time/1e6
    data = []
    T_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    I_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    tiempoMed=len(pnts)*2*delay+(integ_time//1e6)
    tiempoMedMin=tiempoMed//60

    spec.integration_time_micros(integ_time)
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
    print("Tiempo estimado: "+str(tiempoMed) + " segundos // " +str(tiempoMedMin) +" minutos.")
    # Wake up grbl
    s.write("\r\n\r\n".encode())
    time.sleep(1)   # Wait for grbl to initialize 
    #s.flushInput()  # Flush startup text in serial input
    #Setea el la posición inicial como el punto (0,0):home 
    setZero='G92X0Y0F200\r\n'
    s.write(setZero.encode())
    # Espera para calentar en un spot
    #time.sleep(3)
    winsound.Beep(523, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    winsound.Beep(783, 500)
    time.sleep(0.2)
    
    start = time.time()
    for i in tqdm(range(len(pnts)),desc="Avance del barrido: "):
        # COMIENZA EL BARRIDO desde la posición inicial
        movePos='G53X'+str(pnts[i][0])+'Y'+str(pnts[i][1])+'\r\n'
        s.write(movePos.encode())
        time.sleep(delay)
        #print("Punto Nro: "+str(i+1)+" de "+str(len(pnts)), end="\r")
        spectrum = spec.spectrum()
        spectrum[1] = spectrum[1] - bg_ints      # SE RESTA EL RUIDO DE FONDO 
        spectrum = baseline_correction(spectrum) # SE CORRIGE LA LINEA DE BASE EN EL ESPECTRO
        data.append(spectrum)
        np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
        np.savetxt(directorio + exp_name + "\Espectros\\wavelengths.csv", np.array(data)[0,0,:])
        T_map[pnts[i][0],pnts[i][1]] = calc_delta(spectrum)    # CALCULA PARAMETRO TERMOMETRICO
        I_map[pnts[i][0],pnts[i][1]] = calc_I(spectrum)        # CALCULA INTENSIDADES INTEGRADAS
## Remuevo las filas y columnas en cero en caso de haber usado un Salto de pasos
        # Grabo los mapas crudos y modificados
        np.savetxt(directorio + exp_name + "\T_map.csv", T_map)
        np.savetxt(directorio + exp_name + "\I_map.csv", I_map)
        time.sleep(delay)
        winsound.Beep(523, 200)
        
    #Genero y grabo las imagenes de los mapas
    salCol=np.where(~T_map.any(axis=0))[0]
    salLn=np.where(~T_map.any(axis=1))[0]
    T_mapCut=np.delete(T_map, salCol, axis=1)
    T_mapCut=np.delete(T_mapCut, salLn, axis=0)
    salCol=np.where(~I_map.any(axis=0))[0]
    salLn=np.where(~I_map.any(axis=1))[0]
    I_mapCut=np.delete(I_map, salCol, axis=1)
    I_mapCut=np.delete(I_mapCut, salLn, axis=0)
    np.savetxt(directorio + exp_name + "\T_mapCut.csv", T_mapCut)
    np.savetxt(directorio + exp_name + "\I_mapCut.csv", I_mapCut)
    #return T_mapCut
    #return I_mapCut
    plt.imshow(I_mapCut, cmap="jet")      
    print("INTENSIDADES")               # MUESTRA EL MAPA DE INTENSIDADES ABSOLUTAS
    plt.savefig(directorio + exp_name + "\I_mapCut.png", dpi=500)
    plt.show()
    plt.imshow(T_mapCut, cmap="jet")
    print("DELTAS")
    plt.savefig(directorio + exp_name + "\T_mapCut.png", dpi=500)
    plt.show()                          # MUESTRA EL MAPA TERMICO

    # FINALIZACIÓN    
    winsound.Beep(783, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    winsound.Beep(523, 500)
    time.sleep(0.2)
    print("BARRIDO COMPLETADO")
    #Regresa a la posición inicial
    returnZero='G90X0Y0\r\n'
    s.write(returnZero.encode())
    s.close() 

#------------------------------------------------------------------------

#------------------------------------------------------------------------
#RUN SCAN PERO SOLO GUARDA LOS DATOS CRUDOS AL FINAL DEL EXPERIMENTO SIN HACER NINGÚN PROCESAMIENTO

def runScanRaw(pnts,delay,integ_time,notas):
    #%%time
    # Wake up grbl
    s = serial.Serial('COM4',115200)
    s.write("\r\n\r\n".encode())
    time.sleep(1)   # Wait for grbl to initialize 
    #s.flushInput()  # Flush startup text in serial input
    #Setea el la  posición inicial como el punto (0,0):home 
    setZero='G92X0Y0F200\r\n'
    s.write(setZero.encode())    
    AntiDrift_Bck='G53X-10Y-10\r\n'
    s.write(AntiDrift_Bck.encode())
    time.sleep(1)
    AntiDrift_Fwd='G53X10Y10\r\n'
    s.write(AntiDrift_Fwd.encode())
    time.sleep(1)
    spec = Spectrometer.from_first_available()
    exp_name = input("Ingrese nombre del experimento: ")
    # CREA CARPETA PARA EL EXPERIMENTO
    directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    os.mkdir(directorio + exp_name)
    os.mkdir(directorio + exp_name + "\Espectros")
    
##  SCRIPT PARA ESCRIBIR NOTAS.TXT
    # Change the current working directory to the specified directory
    os.chdir(directorio + exp_name)
    #print(os.getcwd())
    newdir=os.getcwd()
    #print(newdir)

    filename = "Notas_del_exp.txt"
    with open(filename, "w") as file:
        file.write(notas)
## TERMINA SCRIPT PARA ESCRIBIR NOTAS.TXT

    # DA UNA IMAGEN TERMICA Y DE INTENSIDADES DE DIMENSIONES steps_x POR steps_y
#    integ_time = 1e6 # TIEMPO DE INTEGRACION EN MICROSEGUNDOS
#    delay = .3       # TIEMPO DE ESPERA ANTES DE MEDIR AL LLEGAR A LA POSICION (SEGUNDOS)
    t=integ_time/1e6
    data = []
    T_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    I_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    tiempoMed=len(pnts)*2*delay+(integ_time//1e6)
    tiempoMedMin=tiempoMed//60

    spec.integration_time_micros(integ_time)
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    #np.savetxt(directorio + exp_name + "\Espectros\\background_wl.csv", np.array(bg_wl))
    np.savetxt(directorio + exp_name + "\Espectros\\background_ints.csv", np.array(bg_ints))
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
    print("Tiempo estimado: "+str(tiempoMed) + " segundos // " +str(tiempoMedMin) +" minutos.")

    # Espera para calentar en un spot
    #time.sleep(3)
    winsound.Beep(523, 1000)
    time.sleep(0.5)

    start = time.time()
    # COMIENZA EL BARRIDO desde la posición inicial MODIFICAR PARA EVITAR EL DRIFT
    for i in tqdm(range(len(pnts)),desc="Avance del barrido: "):
        movePos='G53X'+str(pnts[i][0])+'Y'+str(pnts[i][1])+'\r\n'
        s.write(movePos.encode())
        time.sleep(delay)
        #print("Punto Nro: "+str(i+1)+" de "+str(len(pnts)), end="\r")
        spectrum = spec.spectrum()
        data.append(spectrum) #graba data cruda sin resta de bkgnd
        time.sleep(delay)
        winsound.Beep(523, 200)
#Termina el for

#LOS CALCULOS DE DELTA E INTENSIDAD PASAN PARA EL FINAL
    np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
    np.savetxt(directorio + exp_name + "\Espectros\\wavelengths.csv", np.array(data)[0,0,:])
              
    # FINALIZACIÓN    
    winsound.Beep(783, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    winsound.Beep(523, 500)
    time.sleep(0.2)
    print("BARRIDO COMPLETADO")
    #Regresa a la posición inicial
    returnZero='G90X0Y0\r\n'
    s.write(returnZero.encode())
    s.close() 

    
#------------------------------------------------------------------------
#RUN SCAN PERO con opciones: safe =True:GUARDA LOS DATOS CRUDOS MIENTRAS MIDE, False:Guarda todo al final. Beep=True: hace ruidito cuando toma cada espectro, False:no hace nada
def runScanOptions(pnts,delay,integ_time,notas,safe,beep):
    #%%time
    # Wake up grbl
    s = serial.Serial('COM4',115200)
    s.write("\r\n\r\n".encode())
    time.sleep(1)   # Wait for grbl to initialize 
    #s.flushInput()  # Flush startup text in serial input
    #Setea el la  posición inicial como el punto (0,0):home 
    setZero='G92X0Y0F200\r\n'
    s.write(setZero.encode())    
    AntiDrift_Bck='G53X-10Y-10\r\n'
    s.write(AntiDrift_Bck.encode())
    time.sleep(1)
    AntiDrift_Fwd='G53X10Y10\r\n'
    s.write(AntiDrift_Fwd.encode())
    time.sleep(1)
    spec = Spectrometer.from_first_available()
    exp_name = input("Ingrese nombre del experimento: ")
    # CREA CARPETA PARA EL EXPERIMENTO
    directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    os.mkdir(directorio + exp_name)
    os.mkdir(directorio + exp_name + "\Espectros")
    
##  SCRIPT PARA ESCRIBIR NOTAS.TXT
    # Change the current working directory to the specified directory
    os.chdir(directorio + exp_name)
    #print(os.getcwd())
    newdir=os.getcwd()
    #print(newdir)

    filename = "Notas_del_exp.txt"
    with open(filename, "w") as file:
        file.write(notas)
## TERMINA SCRIPT PARA ESCRIBIR NOTAS.TXT

    # DA UNA IMAGEN TERMICA Y DE INTENSIDADES DE DIMENSIONES steps_x POR steps_y
#    integ_time = 1e6 # TIEMPO DE INTEGRACION EN MICROSEGUNDOS
#    delay = .3       # TIEMPO DE ESPERA ANTES DE MEDIR AL LLEGAR A LA POSICION (SEGUNDOS)
    t=integ_time/1e6
    data = []
    T_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    I_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    tiempoMed=len(pnts)*(2*delay+(integ_time//1e6))
    tiempoMedMin=tiempoMed//60

    spec.integration_time_micros(integ_time)
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    #np.savetxt(directorio + exp_name + "\Espectros\\background_wl.csv", np.array(bg_wl))
    np.savetxt(directorio + exp_name + "\Espectros\\background_ints.csv", np.array(bg_ints))
    np.savetxt(directorio + exp_name + "\Espectros\\wavelengths.csv", np.array(bg_wl))
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
    print("Tiempo estimado: "+str(tiempoMed) + " segundos // " +str(tiempoMedMin) +" minutos.")

    # Espera para calentar en un spot
    #time.sleep(3)
    winsound.Beep(523, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    winsound.Beep(783, 500)
    time.sleep(0.2)
    time.sleep(0.5)

    start = time.time()
    # COMIENZA EL BARRIDO desde la posición inicial MODIFICAR PARA EVITAR EL DRIFT
    for i in tqdm(range(len(pnts)),desc="Avance del barrido: "):
        movePos='G53X'+str(pnts[i][0])+'Y'+str(pnts[i][1])+'\r\n'
        s.write(movePos.encode())
        time.sleep(delay)
        #print("Punto Nro: "+str(i+1)+" de "+str(len(pnts)), end="\r")
        spectrum = spec.spectrum()
        data.append(spectrum) #graba data cruda sin resta de bkgnd
        if safe:
            np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
        if beep:
            winsound.Beep(523, 50)
        time.sleep(delay)
    #Termina el for

#LOS CALCULOS DE DELTA E INTENSIDAD PASAN PARA EL FINAL
    #np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
    #np.savetxt(directorio + exp_name + "\Espectros\\wavelengths.csv", np.array(data)[0,0,:])
              
    # FINALIZACIÓN    
    winsound.Beep(783, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    winsound.Beep(523, 500)
    time.sleep(0.2)
    print("BARRIDO COMPLETADO")
    #Regresa a la posición inicial
    returnZero='G53X0Y0\r\n'
    s.write(returnZero.encode())
    s.close() 

#------------------------------------------------------------------------
#RUN SCAN PERO con opciones: safe =True:GUARDA LOS DATOS CRUDOS MIENTRAS MIDE, False:Guarda todo al final. Beep=True: hace ruidito cuando toma cada espectro, False:no hace nada
def runScanOptions2(port,pnts,delay,integ_time,notas,safe,beep,process,preview):
    #%%time
    # Wake up grbl
    s = serial.Serial(port,115200)
    s.write("\r\n\r\n".encode())
    time.sleep(1)   # Wait for grbl to initialize 
    #s.flushInput()  # Flush startup text in serial input
    #Setea el la  posición inicial como el punto (0,0):home 
    setZero='G92X0Y0F200\r\n'
    s.write(setZero.encode())    
    AntiDrift_Bck='G53X-10Y-10\r\n'
    s.write(AntiDrift_Bck.encode())
    time.sleep(1)
    AntiDrift_Fwd='G53X10Y10\r\n'
    s.write(AntiDrift_Fwd.encode())
    time.sleep(1)
    spec = Spectrometer.from_first_available()
    exp_name = input("Ingrese nombre del experimento: ")
    # CREA CARPETA PARA EL EXPERIMENTO
    directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    os.mkdir(directorio + exp_name)
    os.mkdir(directorio + exp_name + "\Espectros")
    
##  SCRIPT PARA ESCRIBIR NOTAS.TXT
    # Change the current working directory to the specified directory
    os.chdir(directorio + exp_name)
    #print(os.getcwd())
    newdir=os.getcwd()
    #print(newdir)

    filename = "Notas_del_exp.txt"
    with open(filename, "w") as file:
        file.write(notas)
## TERMINA SCRIPT PARA ESCRIBIR NOTAS.TXT

    # DA UNA IMAGEN TERMICA Y DE INTENSIDADES DE DIMENSIONES steps_x POR steps_y
#    integ_time = 1e6 # TIEMPO DE INTEGRACION EN MICROSEGUNDOS
#    delay = .3       # TIEMPO DE ESPERA ANTES DE MEDIR AL LLEGAR A LA POSICION (SEGUNDOS)
    t=integ_time/1e6
    data = []
    T_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    I_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    tiempoMed=len(pnts)*(2*delay+(integ_time//1e6))
    tiempoMedMin=tiempoMed//60

    spec.integration_time_micros(integ_time)
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    #np.savetxt(directorio + exp_name + "\Espectros\\background_wl.csv", np.array(bg_wl))
    np.savetxt(directorio + exp_name + "\Espectros\\background_ints.csv", np.array(bg_ints))
    np.savetxt(directorio + exp_name + "\Espectros\\wavelengths.csv", np.array(bg_wl))
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
    print("Tiempo estimado: "+str(tiempoMed) + " segundos // " +str(tiempoMedMin) +" minutos.")

    # Espera para calentar en un spot
    #time.sleep(3)
    winsound.Beep(523, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    winsound.Beep(783, 500)
    time.sleep(0.2)
    time.sleep(0.5)

    start = time.time()
    # COMIENZA EL BARRIDO desde la posición inicial MODIFICAR PARA EVITAR EL DRIFT
    for i in tqdm(range(len(pnts)),desc="Avance del barrido: "):
        movePos='G53X'+str(pnts[i][0])+'Y'+str(pnts[i][1])+'\r\n'
        s.write(movePos.encode())
        time.sleep(delay)
        #print("Punto Nro: "+str(i+1)+" de "+str(len(pnts)), end="\r")
        spectrum = spec.spectrum()
        
        data.append(spectrum) #graba data cruda sin resta de bkgnd
        spectrum[1]=spectrum[1]-bg_ints
        if safe:
            np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
        if beep:
            winsound.Beep(523, 50)
        if preview:
            T_map[pnts[i][0],pnts[i][1]] = calc_delta(spectrum)    # CALCULA PARAMETRO TERMOMETRICO
            I_map[pnts[i][0],pnts[i][1]] = calc_I(spectrum)        # CALCULA INTENSIDADES INTEGRADAS
## Remuevo las filas y columnas en cero en caso de haber usado un Salto de pasos
        # Grabo los mapas crudos y modificados
            print("Intensidad= "+str(I_map[pnts[i][0],pnts[i][1]]) + "; Delta= " +str(T_map[pnts[i][0],pnts[i][1]]) +" minutos.")
            clear_output(wait=True)
            #np.savetxt(directorio + exp_name + "\T_map.csv", T_map)
            #np.savetxt(directorio + exp_name + "\I_map.csv", I_map)
        time.sleep(delay)
    #Termina el for

#LOS CALCULOS DE DELTA E INTENSIDAD PASAN PARA EL FINAL
    #np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
    #np.savetxt(directorio + exp_name + "\Espectros\\wavelengths.csv", np.array(data)[0,0,:])
              
    # FINALIZACIÓN    
    winsound.Beep(783, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    winsound.Beep(523, 500)
    time.sleep(0.2)
    print("BARRIDO COMPLETADO")
    #Regresa a la posición inicial
    returnZero='G53X0Y0\r\n'
    s.write(returnZero.encode())
    if not safe:
        np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
    if process:
        process_data(exp_name,pnts)
    s.close() 
    
#------------------------------------------------------------------------

def runScanOptions3(port,pnts,delay,integ_time,notas,safe,beep,process,preview,directorio):
    #%%time
    # Wake up grbl
    s = serial.Serial(port,115200)
    s.write("\r\n\r\n".encode())
    time.sleep(1)   # Wait for grbl to initialize 
    #s.flushInput()  # Flush startup text in serial input
    #Setea el la  posición inicial como el punto (0,0):home 
    setZero='G92X0Y0F200\r\n'
    s.write(setZero.encode())    
    AntiDrift_Bck='G53X-10Y-10\r\n'
    s.write(AntiDrift_Bck.encode())
    time.sleep(1)
    AntiDrift_Fwd='G53X10Y10\r\n'
    s.write(AntiDrift_Fwd.encode())
    time.sleep(1)
    spec = Spectrometer.from_first_available()
    exp_name = input("Ingrese nombre del experimento: ")
    # CREA CARPETA PARA EL EXPERIMENTO
    #directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    os.mkdir(directorio + exp_name)
    os.mkdir(directorio + exp_name + "\Espectros")
    print("Nombre del Experimento: "+str(exp_name))
    
##  SCRIPT PARA ESCRIBIR NOTAS.TXT
    # Change the current working directory to the specified directory
    os.chdir(directorio + exp_name)
    #print(os.getcwd())
    newdir=os.getcwd()
    #print(newdir)

    filename = "Notas_del_exp.txt"
    with open(filename, "w") as file:
        file.write(notas)
## TERMINA SCRIPT PARA ESCRIBIR NOTAS.TXT

    # DA UNA IMAGEN TERMICA Y DE INTENSIDADES DE DIMENSIONES steps_x POR steps_y
#    integ_time = 1e6 # TIEMPO DE INTEGRACION EN MICROSEGUNDOS
#    delay = .3       # TIEMPO DE ESPERA ANTES DE MEDIR AL LLEGAR A LA POSICION (SEGUNDOS)
    t=integ_time/1e6
    data = []
    T_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    I_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    tiempoMed=len(pnts)*(2*delay+(integ_time//1e6))
    tiempoMedMin=tiempoMed//60

    spec.integration_time_micros(integ_time)
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    #np.savetxt(directorio + exp_name + "\Espectros\\background_wl.csv", np.array(bg_wl))
    np.savetxt(directorio + exp_name + "\Espectros\\background_ints.csv", np.array(bg_ints))
    np.savetxt(directorio + exp_name + "\Espectros\\wavelengths.csv", np.array(bg_wl))
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
    print("Tiempo estimado: "+str(tiempoMed) + " segundos // " +str(tiempoMedMin) +" minutos.")

    # Espera para calentar en un spot
    #time.sleep(3)
    winsound.Beep(523, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    winsound.Beep(783, 500)
    time.sleep(0.2)
    time.sleep(0.5)

    start = time.time()
    # COMIENZA EL BARRIDO desde la posición inicial MODIFICAR PARA EVITAR EL DRIFT
    for i in tqdm(range(len(pnts)),desc="Avance del barrido: "):
        movePos='G53X'+str(pnts[i][0])+'Y'+str(pnts[i][1])+'\r\n'
        s.write(movePos.encode())
        time.sleep(delay)
        #print("Punto Nro: "+str(i+1)+" de "+str(len(pnts)), end="\r")
        spectrum = spec.spectrum()
        
        data.append(spectrum) #graba data cruda sin resta de bkgnd
        spectrum[1]=spectrum[1]-bg_ints
        if safe:
            np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
        if beep:
            winsound.Beep(523, 50)
        if preview:
            T_map[pnts[i][0],pnts[i][1]] = calc_delta(spectrum)    # CALCULA PARAMETRO TERMOMETRICO
            I_map[pnts[i][0],pnts[i][1]] = calc_I(spectrum)        # CALCULA INTENSIDADES INTEGRADAS
## Remuevo las filas y columnas en cero en caso de haber usado un Salto de pasos
        # Grabo los mapas crudos y modificados
            print("Intensidad= "+str(I_map[pnts[i][0],pnts[i][1]]) + "; Delta= " +str(T_map[pnts[i][0],pnts[i][1]]) +" minutos.")
            clear_output(wait=True)
            #np.savetxt(directorio + exp_name + "\T_map.csv", T_map)
            #np.savetxt(directorio + exp_name + "\I_map.csv", I_map)
        time.sleep(delay)
    #Termina el for

#LOS CALCULOS DE DELTA E INTENSIDAD PASAN PARA EL FINAL
    #np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
    #np.savetxt(directorio + exp_name + "\Espectros\\wavelengths.csv", np.array(data)[0,0,:])
              
    # FINALIZACIÓN    
    winsound.Beep(783, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    winsound.Beep(523, 500)
    time.sleep(0.2)
    print("BARRIDO COMPLETADO")
    #Regresa a la posición inicial
    returnZero= 'G53X'+str(pnts[0][0])+'Y'+str(pnts[0][1])+'\r\n' #Vuelve al primer punto del barrido
    s.write(returnZero.encode())
    if not safe:
        np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
    if process:
        process_data(exp_name,pnts,directorio)
    s.close() 
    
#------------------------------------------------------------------------
#------------------------------------------------------------------------

def runScanOptions4(port,pnts,delay,integ_time,notas,safe,beep,process,preview,directorio):
    #%%time
    # Wake up grbl
    s = serial.Serial(port,115200)
    s.write("\r\n\r\n".encode())
    time.sleep(1)   # Wait for grbl to initialize 
    #s.flushInput()  # Flush startup text in serial input
    #Setea el la  posición inicial como el punto (0,0):home 
    setZero='G92X0Y0F200\r\n'
    s.write(setZero.encode())    
    AntiDrift_Bck='G53X-10Y-10\r\n'
    s.write(AntiDrift_Bck.encode())
    time.sleep(1)
    AntiDrift_Fwd='G53X10Y10\r\n'
    s.write(AntiDrift_Fwd.encode())
    time.sleep(1)
    spec = Spectrometer.from_first_available()
    exp_name = input("Ingrese nombre del experimento: ")
    # CREA CARPETA PARA EL EXPERIMENTO
    #directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    os.mkdir(directorio + exp_name)
    os.mkdir(directorio + exp_name + "\Espectros")
    print("Nombre del Experimento: "+str(exp_name))
    
##  SCRIPT PARA ESCRIBIR NOTAS.TXT
    # Change the current working directory to the specified directory
    os.chdir(directorio + exp_name)
    #print(os.getcwd())
    newdir=os.getcwd()
    #print(newdir)

    filename = "Notas_del_exp.txt"
    with open(filename, "w") as file:
        file.write(notas)
## TERMINA SCRIPT PARA ESCRIBIR NOTAS.TXT

    # DA UNA IMAGEN TERMICA Y DE INTENSIDADES DE DIMENSIONES steps_x POR steps_y
#    integ_time = 1e6 # TIEMPO DE INTEGRACION EN MICROSEGUNDOS
#    delay = .3       # TIEMPO DE ESPERA ANTES DE MEDIR AL LLEGAR A LA POSICION (SEGUNDOS)
    t=integ_time*1e6
    data = []
    T_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    I_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    tiempoMed=len(pnts)*(2*delay+(integ_time//1e6))
    tiempoMedMin=tiempoMed//60

    spec.integration_time_micros(t)
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    #np.savetxt(directorio + exp_name + "\Espectros\\background_wl.csv", np.array(bg_wl))
    np.savetxt(directorio + exp_name + "\Espectros\\background_ints.csv", np.array(bg_ints))
    np.savetxt(directorio + exp_name + "\Espectros\\wavelengths.csv", np.array(bg_wl))
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
    print("Tiempo estimado: "+str(tiempoMed) + " segundos // " +str(tiempoMedMin) +" minutos.")

    # Espera para calentar en un spot
    #time.sleep(3)
    winsound.Beep(523, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    winsound.Beep(783, 500)
    time.sleep(0.2)
    time.sleep(0.5)

    start = time.time()
    # COMIENZA EL BARRIDO desde la posición inicial MODIFICAR PARA EVITAR EL DRIFT
    try:
        for i in tqdm(range(len(pnts)),desc="Avance del barrido: "):
            movePos='G53X'+str(pnts[i][0])+'Y'+str(pnts[i][1])+'\r\n'
            s.write(movePos.encode())
            time.sleep(delay)
            #print("Punto Nro: "+str(i+1)+" de "+str(len(pnts)), end="\r")
            spectrum = spec.spectrum()
            
            data.append(spectrum) #graba data cruda sin resta de bkgnd
            spectrum[1]=spectrum[1]-bg_ints
            if safe:
                np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
            if beep:
                winsound.Beep(523, 50)
            if preview:
                T_map[pnts[i][0],pnts[i][1]] = calc_delta(spectrum)    # CALCULA PARAMETRO TERMOMETRICO
                I_map[pnts[i][0],pnts[i][1]] = calc_I(spectrum)        # CALCULA INTENSIDADES INTEGRADAS
    ## Remuevo las filas y columnas en cero en caso de haber usado un Salto de pasos
            # Grabo los mapas crudos y modificados
                print("Intensidad= "+str(I_map[pnts[i][0],pnts[i][1]]) + "; Delta= " +str(T_map[pnts[i][0],pnts[i][1]]) +" minutos.")
                clear_output(wait=True)
                #np.savetxt(directorio + exp_name + "\T_map.csv", T_map)
                #np.savetxt(directorio + exp_name + "\I_map.csv", I_map)
            time.sleep(delay)
        #Termina el for
    except SeaBreezeError as e:
        # Handle SeaBreezeError specifically
        print(f"SeaBreezeError occurred: {e}")
        # Clean up resources if needed
        # Example: close any open connections or files
        # Example: release any allocated resources
         #Regresa a la posición inicial

    except Exception as e:
        # Handle other unexpected exceptions
        print(f"Unexpected error occurred: {e}")
        # Clean up resources if needed
    finally:

    # FINALIZACIÓN    
        winsound.Beep(783, 500)
        time.sleep(0.2)
        winsound.Beep(659, 500)
        time.sleep(0.2)
        winsound.Beep(523, 500)
        time.sleep(0.2)
        print("BARRIDO COMPLETADO. Retornando a posición inicial. Cerrando puertos.")
        #Regresa a la posición inicial
        returnZero= 'G53X'+str(pnts[0][0])+'Y'+str(pnts[0][1])+'\r\n' #Vuelve al primer punto del barrido
        s.write(returnZero.encode())
        if not safe:
            np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
        if process:
            process_data(exp_name,pnts,directorio)
        s.close() 
        spec.close()
    
#------------------------------------------------------------------------



#RUN SCAN PERO SOLO GUARDA LOS DATOS CRUDOS MIENTRAS MIDE SIN HACER NINGÚN PROCESAMIENTO
def runScanRawSafe(pnts,delay,integ_time,notas):
    #%%time
    # Wake up grbl
    s = serial.Serial('COM4',115200)
    s.write("\r\n\r\n".encode())
    time.sleep(1)   # Wait for grbl to initialize 
    #s.flushInput()  # Flush startup text in serial input
    #Setea el la  posición inicial como el punto (0,0):home 
    setZero='G92X0Y0F200\r\n'
    s.write(setZero.encode())    
    AntiDrift_Bck='G53X-10Y-10\r\n'
    s.write(AntiDrift_Bck.encode())
    time.sleep(1)
    AntiDrift_Fwd='G53X10Y10\r\n'
    s.write(AntiDrift_Fwd.encode())
    time.sleep(1)
    spec = Spectrometer.from_first_available()
    exp_name = input("Ingrese nombre del experimento: ")
    # CREA CARPETA PARA EL EXPERIMENTO
    directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    os.mkdir(directorio + exp_name)
    os.mkdir(directorio + exp_name + "\Espectros")
    
##  SCRIPT PARA ESCRIBIR NOTAS.TXT
    # Change the current working directory to the specified directory
    os.chdir(directorio + exp_name)
    #print(os.getcwd())
    newdir=os.getcwd()
    #print(newdir)

    filename = "Notas_del_exp.txt"
    with open(filename, "w") as file:
        file.write(notas)
## TERMINA SCRIPT PARA ESCRIBIR NOTAS.TXT

    # DA UNA IMAGEN TERMICA Y DE INTENSIDADES DE DIMENSIONES steps_x POR steps_y
#    integ_time = 1e6 # TIEMPO DE INTEGRACION EN MICROSEGUNDOS
#    delay = .3       # TIEMPO DE ESPERA ANTES DE MEDIR AL LLEGAR A LA POSICION (SEGUNDOS)
    t=integ_time/1e6
    data = []
    T_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    I_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    tiempoMed=len(pnts)*2*delay+(integ_time//1e6)
    tiempoMedMin=tiempoMed//60

    spec.integration_time_micros(integ_time)
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    #np.savetxt(directorio + exp_name + "\Espectros\\background_wl.csv", np.array(bg_wl))
    np.savetxt(directorio + exp_name + "\Espectros\\background_ints.csv", np.array(bg_ints))
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
    print("Tiempo estimado: "+str(tiempoMed) + " segundos // " +str(tiempoMedMin) +" minutos.")

    # Espera para calentar en un spot
    #time.sleep(3)
    winsound.Beep(523, 1000)
    time.sleep(0.5)

    start = time.time()
    # COMIENZA EL BARRIDO desde la posición inicial MODIFICAR PARA EVITAR EL DRIFT
    for i in tqdm(range(len(pnts)),desc="Avance del barrido: "):
        movePos='G53X'+str(pnts[i][0])+'Y'+str(pnts[i][1])+'\r\n'
        s.write(movePos.encode())
        time.sleep(delay)
        #print("Punto Nro: "+str(i+1)+" de "+str(len(pnts)), end="\r")
        spectrum = spec.spectrum()
        data.append(spectrum) #graba data cruda sin resta de bkgnd
        np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
        time.sleep(delay)
        winsound.Beep(523, 200)
#Termina el for

#LOS CALCULOS DE DELTA E INTENSIDAD PASAN PARA EL FINAL
    #np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
    np.savetxt(directorio + exp_name + "\Espectros\\wavelengths.csv", np.array(data)[0,0,:])
              
    # FINALIZACIÓN    
    winsound.Beep(783, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    winsound.Beep(523, 500)
    time.sleep(0.2)
    print("BARRIDO COMPLETADO")
    #Regresa a la posición inicial
    returnZero='G90X0Y0\r\n'
    s.write(returnZero.encode())
    s.close()
    #processData()
    
#RUN SCAN Y MUESTRA LOS ESPECTROS A MEDIDA QUE LOS VA TOMANDO
def runScanPlot(pnts,delay,integ_time,notas):
    #%%time
    s = serial.Serial('COM4',115200)
    spec = Spectrometer.from_first_available()
    exp_name = input("Ingrese nombre del experimento: ")
    # CREA CARPETA PARA EL EXPERIMENTO
    directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    os.mkdir(directorio + exp_name)
    path = r"C:\\Users\User\Desktop\PhDceci\notasTEST.txt"
    with open(r"C:\\Users\User\Desktop\PhDceci\notasTEST.txt", 'w') as f:
        f.write(notas)
             
    os.mkdir(directorio + exp_name + "\Espectros")
    # DA UNA IMAGEN TERMICA Y DE INTENSIDADES DE DIMENSIONES steps_x POR steps_y
#    integ_time = 1e6 # TIEMPO DE INTEGRACION EN MICROSEGUNDOS
#    delay = .3       # TIEMPO DE ESPERA ANTES DE MEDIR AL LLEGAR A LA POSICION (SEGUNDOS)
    t=integ_time/1e6
    data = []
    T_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    I_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    tiempoMed=len(pnts)*(delay+integ_time)//1e6
    tiempoMedMin=tiempoMed//60

    spec.integration_time_micros(integ_time)
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    bg_wl, bg_ints = spec.spectrum()
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
    print("Tiempo estimado: "+str(tiempoMed) + " segundos // " +str(tiempoMedMin) +" minutos.")
    # Wake up grbl
    s.write("\r\n\r\n".encode())
    time.sleep(1)   # Wait for grbl to initialize 
    #s.flushInput()  # Flush startup text in serial input
    #Setea el la posición inicial como el punto (0,0):home 
    setZero='G92X0Y0F200\r\n'
    s.write(setZero.encode())
    # Espera para calentar en un spot
    #time.sleep(3)
    winsound.Beep(523, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    winsound.Beep(783, 500)
    time.sleep(0.2)
    
    start = time.time()
    for i in tqdm(range(len(pnts)),desc="Avance del barrido: "):
        # COMIENZA EL BARRIDO desde la posición inicial
        movePos='G53X'+str(pnts[i][0])+'Y'+str(pnts[i][1])+'\r\n'
        s.write(movePos.encode())
        #print("Punto Nro: "+str(i+1)+" de "+str(len(pnts)), end="\r")
        spectrum = spec.spectrum()
        spectrum[1] = spectrum[1] - bg_ints      # SE RESTA EL RUIDO DE FONDO 
        spectrum = baseline_correction(spectrum) # SE CORRIGE LA LINEA DE BASE EN EL ESPECTRO
        data.append(spectrum)
        ##   PLOT
        plt.plot(spectrum[0], spectrum[1])
        plt.xlim(500,700)
        #plt.ylim(1000,2500)
        plt.autoscale(True)
        plt.show()
                
        np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
        np.savetxt(directorio + exp_name + "\Espectros\\wavelengths.csv", np.array(data)[0,0,:])
        T_map[pnts[i][0],pnts[i][1]] = calc_delta(spectrum)    # CALCULA PARAMETRO TERMOMETRICO
        I_map[pnts[i][0],pnts[i][1]] = calc_I(spectrum)        # CALCULA INTENSIDADES INTEGRADAS
        
        ## Remuevo las filas y columnas en cero en caso de haber usado un Salto de pasos
        salCol=np.where(~T_map.any(axis=0))[0]
        salLn=np.where(~T_map.any(axis=1))[0]
        T_mapCut=np.delete(T_map, salCol, axis=1)
        T_mapCut=np.delete(T_mapCut, salLn, axis=0)
        salCol=np.where(~I_map.any(axis=0))[0]
        salLn=np.where(~I_map.any(axis=1))[0]
        I_mapCut=np.delete(I_map, salCol, axis=1)
        I_mapCut=np.delete(I_mapCut, salLn, axis=0)
        # Grabo los mapas crudos y modificados
        np.savetxt(directorio + exp_name + "\T_map.csv", T_map)
        np.savetxt(directorio + exp_name + "\I_map.csv", I_map)
        np.savetxt(directorio + exp_name + "\T_mapCut.csv", T_map)
        np.savetxt(directorio + exp_name + "\I_mapCut.csv", I_map)
        time.sleep(int(delay+t))
    #Genero y grabo las imagenes de los mapas
    plt.imshow(I_mapCut, cmap="jet")      
    print("INTENSIDADES")               # MUESTRA EL MAPA DE INTENSIDADES ABSOLUTAS
    plt.savefig(directorio + exp_name + "\I_mapCut.png", dpi=500)
    plt.show()
    plt.imshow(T_mapCut, cmap="jet")
    print("DELTAS")
    plt.savefig(directorio + exp_name + "\T_mapCut.png", dpi=500)
    plt.show()                          # MUESTRA EL MAPA TERMICO

    # FINALIZACIÓN    
    winsound.Beep(523, 500)
    time.sleep(0.2)
    winsound.Beep(783, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    print("BARRIDO COMPLETADO")
    #Regresa a la posición inicial
    returnZero='G90X0Y0\r\n'
    s.write(returnZero.encode())

    s.close() 

#---------------------------------------------------------------------------
# ANGULAR
def scan_angular(tinteg,reps,ang_ini,ang_fin,step,delay,stepmode,notas):
    data = []
    spec = Spectrometer.from_first_available()
    spec.integration_time_micros(tinteg)  # TIEMPO DE INTEGRACION EN MICROSEGUNDOS
    exp_name = input("Ingrese nombre del experimento: ")
    #s = serial.Serial('COM4',115200)
    #s.write("\r\n\r\n".encode())
    time.sleep(1)   # Wait for grbl to initialize 
    #setZero='G92X0Y0F200\r\n'
    #s.write(setZero.encode())
    # CREA CARPETA PARA LOS DATOS
    directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    os.mkdir(directorio + exp_name)    
    os.mkdir(directorio + exp_name + "\Espectros")
    
    ##  SCRIPT PARA ESCRIBIR NOTAS.TXT
    # Change the current working directory to the specified directory
    os.chdir(directorio + exp_name)
    #print(os.getcwd())
    newdir=os.getcwd()
    #print(newdir)
    filename = "Notas_del_exp.txt"
    with open(filename, "w") as file:
        file.write(notas)
        
    input("Apague el laser y presione Enter para iniciar adquisición del Backgound.")
    print("Tomando background...") # REALIZAR CON EL SERVO BLOQUEANDO EL LASER
    time.sleep(2)
    bg_spectrum = spec.spectrum()#[:,2:]  # MEDICION DEL RUIDO DE FONDO
    bg_wl, bg_ints = bg_spectrum
    input("Background listo. Encienda el laser y presione Enter para comenzar.")
    start = time.time()  # COMIENZA EL CONTEO DEL TIEMPO
    deltas = []
    ints = []
    tita = []
    setZeroAngle()
    pnts=int((ang_fin-ang_ini)*200/(360*stepmode))
    #pasos_ang=int((ang_fin-ang_ini)/delta_ang)
    # COMIENZA EL BARRIDO desde la posición inicial MODIFICAR PARA EVITAR EL DRIFT
    for i in tqdm(range(pnts),desc="Avance del barrido: "):
        current_ang=i*1.8
        moveToAngle(current_ang,1) # stepmode=1 (full step)
        #s.write(movePos.encode())
        time.sleep(delay)
        print("Angulo actual: "+str(current_ang), end="\r")
        
        for i in range(reps):
            spectrum = spec.spectrum()
            spectrum[1] = spectrum[1] - bg_ints      # SE RESTA EL RUIDO DE FONDO 
            spectrum = baseline_correction(spectrum) # SE CORRIGE LA LINEA DE BASE EN EL ESPECTRO
            data.append(spectrum) #graba data cruda sin resta de bkgnd
            plotSpec(spectrum[0],300,750,spectrum[1])
            time.sleep(delay)
        winsound.Beep(523, 200)
        clear_output(wait=True)
    #Termina el for

#LOS CALCULOS DE DELTA E INTENSIDAD PASAN PARA EL FINAL
    np.savetxt(directorio + exp_name + "\Espectros\\raw_spectrum.csv", np.array(data)[:,1,:])
    np.savetxt(directorio + exp_name + "\Espectros\\wavelengths.csv", np.array(data)[0,0,:])
              
    # FINALIZACIÓN    
    winsound.Beep(783, 500)
    time.sleep(0.2)
    winsound.Beep(659, 500)
    time.sleep(0.2)
    winsound.Beep(523, 500)
    time.sleep(0.2)
    print("BARRIDO COMPLETADO")
    #Regresa a la posición inicial
    moveToAngle(0,1)
#----------------------------------------------------------------------------------

### FUNCTIONS TO ANALIZE DATA AND RESULTS

def processData(directorio):
    #directorio=r"C:\\Users\User\Desktop\PhDceci\ "
    exp_name = input("Ingrese nombre del experimento: ")
    with open(directorio + exp_name + "\Espectros\\wavelengths.csv", 'r') as csvfile:
    # create a reader object
        bg_wl = csv.reader(csvfile)
    with open(directorio + exp_name + "\Espectros\\background_ints.csv", 'r') as csvfile:
    # create a reader object
        bg_ints = csv.reader(csvfile)
    
    with open(directorio + exp_name + "\Espectros\\raw_spectrum.csv", 'r') as csvfile:
    # create a reader object
        data = csv.reader(csvfile)    

    for i in range(len(data)):
        spectrum=np.array(data)[i,1,:]-bg_ints
        spectrum = baseline_correction(spectrum) # SE CORRIGE LA LINEA DE BASE EN EL ESPECTRO    
        T_map[pnts[i][0],pnts[i][1]] = calc_delta(spectrum)    # CALCULA PARAMETRO TERMOMETRICO
        I_map[pnts[i][0],pnts[i][1]] = calc_I(spectrum) # CALCULA INTENSIDADES INTEGRADAS        
        np.savetxt(directorio + exp_name + "\T_map.csv", T_map)
        np.savetxt(directorio + exp_name + "\I_map.csv", I_map)
## Remuevo las filas y columnas en cero en caso de haber usado un Salto de pasos
    if skip > 1:
        salCol=np.where(~T_map.any(axis=0))[0]
        salLn=np.where(~T_map.any(axis=1))[0]
        T_mapCut=np.delete(T_map, salCol, axis=1)
        T_mapCut=np.delete(T_mapCut, salLn, axis=0)
        salCol=np.where(~I_map.any(axis=0))[0]
        salLn=np.where(~I_map.any(axis=1))[0]
        I_mapCut=np.delete(I_map, salCol, axis=1)
        I_mapCut=np.delete(I_mapCut, salLn, axis=0)
            # Grabo los mapas crudos y modificados
        np.savetxt(directorio + exp_name + "\T_mapCut.csv", T_map)
        np.savetxt(directorio + exp_name + "\I_mapCut.csv", I_map)
        print("INTENSIDADES")               # MUESTRA EL MAPA DE INTENSIDADES ABSOLUTAS        
        plt.imshow(I_mapCut, cmap="jet")      
        plt.savefig(directorio + exp_name + "\I_mapCut.png", dpi=500)
        plt.show()
        print("DELTAS")
        plt.imshow(T_mapCut, cmap="jet")
        plt.savefig(directorio + exp_name + "\T_mapCut.png", dpi=500)
        plt.show() 
                        # MUESTRA EL MAPA TERMICO
    else:
        print("INTENSIDADES")  
        plt.imshow(I_map, cmap="jet")      
        plt.savefig(directorio + exp_name + "\I_map.png", dpi=500)
        plt.show()   
        print("DELTAS")
        plt.imshow(T_map, cmap="jet")
        plt.savefig(directorio + exp_name + "\T_map.png", dpi=500)
        plt.show()  
        

def processInt_win_wend(pnts,win,wend,directorio):
    #directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    exp_name = input("Ingrese nombre del experimento: ")
    with open(directorio + exp_name + "\Espectros\\wavelengths.csv", 'r') as csvfile:
    # create a reader object
        bg_wl = csv.reader(csvfile)
    with open(directorio + exp_name + "\Espectros\\background_ints.csv", 'r') as csvfile:
    # create a reader object
        bg_ints = csv.reader(csvfile)
    
    with open(directorio + exp_name + "\Espectros\\raw_spectrum.csv", 'r') as csvfile:
    # create a reader object
        data = csv.reader(csvfile)    

    for i in range(len(data)):
        spectrum=np.array(data)[i,1,:]-bg_ints
        spectrum = baseline_correction(spectrum) # SE CORRIGE LA LINEA DE BASE EN EL ESPECTRO    
        Integ_map[pnts[i][0],pnts[i][1]] = calc_I_win_wend(spectrum,win,wend) # CALCULA INTENSIDADES INTEGRADAS        

## Remuevo las filas y columnas en cero en caso de haber usado un Salto de pasos
    if skip > 1:
        salCol=np.where(~Integ_map.any(axis=0))[0]
        salLn=np.where(~Integ_map.any(axis=1))[0]
        Integ_mapCut=np.delete(Integ_map, salCol, axis=1)
        Integ_mapCut=np.delete(Integ_mapCut, salLn, axis=0)
            # Grabo los mapas crudos y modificados
        print("INTENSIDADES")               # MUESTRA EL MAPA DE INTENSIDADES ABSOLUTAS        
        plt.imshow(Integ_mapCut, cmap="jet")      
        plt.show()
        
                        # MUESTRA EL MAPA TERMICO
    else:
        print("INTENSIDADES")  
        plt.imshow(Integ_map, cmap="jet")      
        plt.show()   


#--------------------------------------------------------------------------------------
def processDelta_win_wend(pnts,start1,end1,start2,end2,directorio):
    #directorio=r"C:\\Users\User\Desktop\PhDceci\\"
    exp_name = input("Ingrese nombre del experimento: ")
    with open(directorio + exp_name + "\Espectros\\wavelengths.csv", 'r') as csvfile:
    # create a reader object
        bg_wl = csv.reader(csvfile)
    with open(directorio + exp_name + "\Espectros\\background_ints.csv", 'r') as csvfile:
    # create a reader object
        bg_ints = csv.reader(csvfile)
    
    with open(directorio + exp_name + "\Espectros\\raw_spectrum.csv", 'r') as csvfile:
    # create a reader object
        data = csv.reader(csvfile)    

    for i in range(len(data)):
        spectrum=np.array(data)[i,1,:]-bg_ints
        spectrum = baseline_correction(spectrum) # SE CORRIGE LA LINEA DE BASE EN EL ESPECTRO    
        #Integ_map[pnts[i][0],pnts[i][1]] = calc_I_win_wend(spectrum,win,wend) # CALCULA INTENSIDADES INTEGRADAS   
        Delta_map[pnts[i][0],pnts[i][1]] = calc_delta_win_wend(spectrum,start1,end1,start2,end2) # CALCULA DELTAS  

## Remuevo las filas y columnas en cero en caso de haber usado un Salto de pasos
    if skip > 1:
        salCol=np.where(~Delta_map.any(axis=0))[0]
        salLn=np.where(~Delta_map.any(axis=1))[0]
        Delta_mapCut=np.delete(Delta_map, salCol, axis=1)
        Delta_mapCut=np.delete(Delta_mapCut, salLn, axis=0)
            # Grabo los mapas crudos y modificados
        print("INTENSIDADES")               # MUESTRA EL MAPA DE INTENSIDADES ABSOLUTAS        
        plt.imshow(Delta_mapCut, cmap="jet")      
        plt.show()
        
                        # MUESTRA EL MAPA TERMICO
    else:
        print("INTENSIDADES")  
        plt.imshow(Delta_map, cmap="jet")      
        plt.show()   


def plotSpec(wvs,wl_in,wl_fin,data):
    x=wvs[wl_in:wl_fin]
    y=data[wl_in:wl_fin]
    plt.plot(x, y)
    # add axis labels and a title
    plt.xlabel('Wavelenght (nm)')
    plt.ylabel('Intensity (a. u.)')
    plt.title('Last Spectrum')
    plt.show()
    
#---------------------------------
def plot_mapcurves_y(y_list):
    """
    Plots multiple curves in a single plot.

    Arguments:
    x -- a list of x coordinates
    y_list -- a list of lists containing y coordinates for each curve
    """
    x = [j for j in range(len(y_list[0]))]
    # plot each data set as a curve using a for loop
    for i, y in enumerate(y_list):
        label = 'Curve ' + str(i+1)
        plt.plot(x, y, '-o', label=label)

    # add axis labels and a title
    plt.xlabel('X-axis')
    plt.ylabel('Y-axis')
    plt.title('My Plot')
    # add a legend
    plt.legend()
    # show the plot
    plt.show()                  
                   
 #--------------------------------------                  
#FUNCION PARA LEER EL MAPA EN TIEMPO REAL
def showDeltaMap(file,direct,delay):
    exp_name = str(file)
    # CREA CARPETA PARA EL EXPERIMENTO
    directorio=r"C:\\Users\User\Desktop\PhDceci\ "
    
    
#### PROCESAMIENTO DE DATOS OBTENIDOS EN MODO SCANRAW

def process_data(exp_name,pnts,directorio): #definir el directorio donde están los espectros. 
    import PathGenerator as pg
    #ej:path = "C:\\Users\leona\Desktop\ThermoUC\EL014_superred_02\Espectros"
    #directorio = r"C:\\Users\User\Desktop\PhDceci\\"
    path=directorio + exp_name + "\Espectros"
    filename_wl = "wavelengths.csv"
    filename_bkg= "background_ints.csv"
    filename_specs = "raw_spectrum.csv"
    pg.stepmode()
    full_path_wl = "{}\{}".format(path, filename_wl)
    full_path_bkg = "{}\{}".format(path, filename_bkg)
    full_path_specs = "{}\{}".format(path, filename_specs)
    wl = np.genfromtxt(full_path_wl)
    #print("wavelenghts: " + wl)
    bkg = np.genfromtxt(full_path_bkg)
    #print("background: " + bkg)
    dataR = np.genfromtxt(full_path_specs)
    print("nro de columnas en data: "+str(len(dataR)))
    ## reconstrucción de los datos para compatibilizar con el formato del array obtenido en el modo Scan normal

    data=np.zeros((len(dataR),2,len(dataR[0])))
    for i in range(len(dataR[1])):
        data[:,0,i]=wl[i]
    for j in range(len(dataR)):
        for i in range(len(dataR[1])):
            data[j,1,i]=dataR[j,i]

    T_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    I_map = np.zeros((max(maxi(pnts,0))+1,max(maxi(pnts,1))+1))
    for i in range(len(pnts)):
        spectrum=data[i]
        spectrum[1]=spectrum[1]-bkg
        spectrum = baseline_correction(spectrum) # SE CORRIGE LA LINEA DE BASE EN EL ESPECTRO    
        T_map[pnts[i][0],pnts[i][1]] = calc_delta(spectrum)    # CALCULA PARAMETRO TERMOMETRICO
        I_map[pnts[i][0],pnts[i][1]] = calc_I(spectrum) # CALCULA INTENSIDADES INTEGRADAS      
        #print(T_map[pnts[i][0],pnts[i][1]])
        #print(I_map[pnts[i][0],pnts[i][1]])
    np.savetxt(directorio + exp_name + "\T_map.csv", T_map)
    np.savetxt(directorio + exp_name + "\I_map.csv", I_map)
    
   # print("INTENSIDADES")    
    #plt.imshow(I_map, cmap="jet") 
    #plt.colorbar(orientation='vertical')
    #plt.savefig(directorio + exp_name +  "\I_map.png", dpi=500)
    #plt.show()
    
    #plt.savefig(directorio + exp_name + "\I_map.png", dpi=500)
    #print("DELTAS")
    #plt.imshow(T_map, cmap="jet")
    #plt.colorbar(orientation='vertical')
    #plt.savefig(directorio + exp_name +  "\T_map.png", dpi=500)
       #plt.savefig(directorio + exp_name + "\T_map.png", dpi=500)
    #plt.show()
    
    #EN CASO DE HABER UN SKIP, HAGO UN RECORTE DE LOS MAPAS 
    # create a 2D array
    arrT = np.array(T_map)
    arrI = np.array(I_map)
    # get the indices of columns that are not equal to 0.0
    idcolsT = np.where(np.any(arrT != 0, axis=0))[0]
    idcolsI = np.where(np.any(arrI != 0, axis=0))[0]
    # get the columns that are not equal to 0.0
    new_arrT = arrT[:, idcolsT]
    new_arrI = arrI[:, idcolsI]
    # create a 2D array
    # get the indices of rows that are not equal to 0.0
    idrowsT = np.where(np.any(new_arrT != 0, axis=1))[0]
    idrowsI = np.where(np.any(new_arrI != 0, axis=1))[0]
    # get the rows that are not equal to 0.0
    TmapCut = new_arrT[idrowsT, :]
    TmapCut = TmapCut[:-1, :]
    # create a 2D array

    ImapCut = new_arrI[idrowsI, :]
    ImapCut = ImapCut[:-1, :]
    np.savetxt(directorio + exp_name +  "\T_mapCut.csv", TmapCut)
    np.savetxt(directorio + exp_name +  "\I_mapCut.csv", ImapCut)

    #directory_TImap = r"C:\Users\leona\Desktop\ThermoUC\ E94SuperRed_07"
    print("INTENSIDADES")               # MUESTRA EL MAPA DE INTENSIDADES ABSOLUTAS
    plt.imshow(ImapCut, cmap="jet")
    plt.colorbar(orientation='vertical')
    plt.savefig(directorio + exp_name +  "\I_mapCut.png", dpi=500)
    plt.show()
    print("DELTAS")               # MUESTRA EL MAPA DE INTENSIDADES ABSOLUTAS
    plt.imshow(TmapCut, cmap="jet")
    plt.colorbar(orientation='vertical')
    plt.savefig(directorio + exp_name +  "\T_mapCut.png", dpi=500)
    plt.show()
    #return ImapCut
    #return TmapCut
    print("Datos de salida: ImapCut, TmapCut")




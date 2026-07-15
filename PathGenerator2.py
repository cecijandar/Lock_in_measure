from seabreeze.spectrometers import Spectrometer
import matplotlib.pyplot as plt
import matplotlib.animation as anim
import numpy as np
from matplotlib import pyplot as plt
import serial
import os
import winsound

#distporPaso=3 # 3 micrones por paso CAMBIAR SI SE USA MICROSTEP!!!
def stepmode():
    global distporPaso
    stepmode=input("Indique el modo de MicroStepping: {1, 1/2, 1/4, 1/8, 1/16}" )
    if stepmode == "1":
        distporPaso=3 # En micrones. Es la distancia que se mueve en micrones por cada paso del motor (en modo FullStep)
        print("Stepping mode = Full Step --> " +str(distporPaso) + " micrones por step")
    elif stepmode == "1/2":
        distporPaso=1.55 # En micrones. Es la distancia que se mueve en micrones por cada paso del motor (en modo FullStep)        
        print("Stepping mode = Half Step --> " +str(distporPaso) + " micrones por step")
    elif stepmode == "1/4":
        distporPaso=0.77 # En micrones. Es la distancia que se mueve en micrones por cada paso del motor (en modo FullStep)        
        print("Stepping mode = Quarter Step --> " +str(distporPaso) + " micrones por step")
    elif stepmode == "1/8":
        distporPaso=0.4 # En micrones. Es la distancia que se mueve en micrones por cada paso del motor (en modo FullStep)        
        print("Stepping mode = Eighth Step --> " +str(distporPaso) + " micrones por step")
    elif stepmode == "1/16":
        distporPaso=0.19 # En micrones. Es la distancia que se mueve en micrones por cada paso del motor (en modo FullStep)        
        print("Stepping mode = Sixtenth Step --> " +str(distporPaso) + " micrones por step")
""" SCAN RANDOM 
#Función para general un sampleo random de N puntos en la ventana Lx,Ly """

def RandomPath(N,Lx,Ly):
    np.random.randint((Lx//distporPaso,Ly//distporPaso), size=(N, 2))
    
""" SCAN ESPIRALADO 
#Función para general un barrido espiralado a partir de dimensiones y pasos """

def line(length,orientation,step,back,repetition):
    print("Rutina lineal")
    posx=0
    posy=0
    pos=[[0,0]]
    N=int(length/(step*distporPaso))
    posx=0
    posy=0
    for r in range(int(repetition)):
        if back==True:
            direc=(-1)**r
        elif back==False:
            direc=1
        for n in range (N):
            #diry=(-1)**n
            if orientation=="x" or "X":
                posx=posx+direc*step
                pos.append([posx,posy])
            elif orientation=="y" or "Y":
                posy=posy+direc*step
                pos.append([posx,posy])
            else:
                print("Error en orientación")
    return(pos)

def spiral(sizeXY,step):
    print("Espiral derecha")
    posx=0
    posy=0
    pos=[[0,0]]
    N=int(sizeXY/(step*distporPaso))
    posx=0
    posy=0
    for n in range (N):
        dirx=(-1)**(n+1)
        diry=(-1)**n
        for i in range(n):
            posx=posx+dirx*step
            pos.append([posx,posy])
            
        for i in range(n):
            posy=posy+diry*step
            pos.append([posx,posy])
    pos.pop()
    return(pos)

""" SCAN ZIGZAG
# Función para general un tipo ZigZag en la dirección x, es decir, las lineas se barren en la dir. "x" y los pasos en la dirección "y" """

def zgy(sizeX,sizeY,step):
    print("Scan ZigZag Y")
    posx=0
    posy=0
    pos=[[0,0]]
    Nx=int(sizeX/(step*distporPaso))
    Ny=int(sizeY/(step*distporPaso))
    for n in range (Ny):
        dirx=(-1)**(n)
        for i in range(Nx):
            posx=posx+dirx*step
            pos.append([posx,posy])
        posy=posy+step
        pos.append([posx,posy])
    pos.pop()
    return(pos)

""" Función para general un tipo ZigZag en la dirección x, es decir, las lineas se barren # en la dir. "y" y los pasos en la dirección "x"  """
def zgx(sizeX,sizeY,step):
    print("Scan ZigZag X")
    posx=0
    posy=0
    pos=[[0,0]]
    Nx=int(sizeX/(step*distporPaso))
    Ny=int(sizeY/(step*distporPaso))
    posx=0
    posy=0
    for n in range (Nx):
        diry=(-1)**(n)
        for i in range(Ny):
            posy=posy+diry*step
            pos.append([posx,posy])
        posx=posx+step
        pos.append([posx,posy])
    pos.pop()
    return(pos)

# Función para ejecutar el scan dado por la lista de puntos dada y con un tiempo de espera entre cada punto

        

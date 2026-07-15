import numpy as np
import time
import matplotlib.pyplot as plt
from IPython.display import clear_output
import os
import csv

def open_file_general(directory_path, file_name):
    """
    Opens a file located in a specified directory.

    Arguments:
    directory_path -- the path to the directory where the file is located
    file_name -- the name of the file to open
    """
    # combine the directory path and file name to create a file path
    file_path = os.path.join(directory_path, file_name)

    # open the file and read its contents
    with open(file_path, 'r') as file:
        file_contents = file.read()

    # return the file contents
    return file_contents


#IMPORTA CSV EN FORMA DE FUNCIÓN
def open_file(directory_path, file_name):
    # combine the directory path and file name to create a file path
    file_path = os.path.join(directory_path, file_name)
    with open(file_path, 'r') as csvfile:
        csvreader = csv.reader(csvfile,delimiter='\t')
        # The 'data' variable will hold the data from the CSV file
        data = []
        for row in csvreader:
            data.append(row)

    N = len(data)  # number of rows
    M = 1  # number of columns

    colums = [[0 for j in range(M)] for i in range(N)]

    for i in range(len(data)):
        colums[i]=[float(x) for x in data[i][0].split()]
    # open the file and read its contents

    # return the file contents
    return colums

def build_map(pnts, specs):
    """
    Construye una grilla hiperespectral a partir de las coordenadas y los espectros.

    Parámetros
    ----------
    pnts  : lista o array (n_points, 2)  — coordenadas [x, y] en µm, en orden de medición
    specs : array (n_points, n_wl)       — espectros en el mismo orden

    Retorna
    -------
    grid   : array (ny, nx, n_wl)  — grilla hiperespectral
    xs     : array (nx,)           — coordenadas x únicas [µm]
    ys     : array (ny,)           — coordenadas y únicas [µm]
    """
    pnts  = np.asarray(pnts)
    specs = np.asarray(specs)

    xs = np.unique(pnts[:, 0])
    ys = np.unique(pnts[:, 1])

    x_idx = {x: i for i, x in enumerate(xs)}
    y_idx = {y: i for i, y in enumerate(ys)}

    grid = np.full((len(ys), len(xs), specs.shape[1]), np.nan)

    for k, (x, y) in enumerate(pnts):
        grid[y_idx[y], x_idx[x], :] = specs[k]

    return grid, xs, ys


def get_spectrum(grid, ix, iy):
    """Retorna el espectro del punto (ix, iy) del mapa."""
    return grid[iy, ix, :]
# ── Uso ──────────────────────────────────────────────────────────────────────
# grid, xs, ys = build_map(pnts, specs)
#
# spec = get_spectrum(grid, 5, 2)  # espectro del punto (5, 2)
# img  = np.nansum(grid[:, :, mask], axis=2)       # imagen integrada en banda `mask`

def spectral_image(grid, wavelengths, wl_min, wl_max):
    idx = np.where((wavelengths >= wl_min) & (wavelengths <= wl_max))[0]
    return np.nansum(grid[:, :, idx], axis=2)


def plot_multiple_curves(wvs,specs,*data, labels=None):
    # create a figure and axis object
    fig, ax = plt.subplots()
    x=wvs
    # plot the data for each curve
    for i in range(len(data)):
        y = specs[data[i]]
       
        if labels is None:
            ax.plot(x, y)
        else:
            ax.plot(x, y, label=labels[i])

    # set the labels for x and y axes
    ax.set_xlabel('X-axis')
    ax.set_ylabel('Y-axis')

    # set the title of the plot
    ax.set_title('Plot of Multiple Curves')

    # add a legend
    if labels is not None:
        ax.legend()

    # show the plot
    plt.show()

def plot_mapcurves(y_list):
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
    
def colormap(dataset):
    # Plot the data as a 2D color map
    fig, ax = plt.subplots()
    ax.imshow(dataset, cmap='jet')
    # Show the plot
    plt.show()
    
# call the open_file function to open a file named "example.txt"

def plot_profiles(img, xs=None, ys=None, rows=None, cols=None, title=""):
    ny, nx = img.shape
    if xs is None: xs = np.arange(nx)
    if ys is None: ys = np.arange(ny)

    if rows is not None and isinstance(rows, int):
        rows = [rows]
    if cols is not None and isinstance(cols, int):
        cols = [cols]

    fig, ax = plt.subplots(figsize=(6, 4))

    if rows is not None:
        for r in rows:
            ax.plot(xs, img[r, :], label=f"y={ys[r]:.0f}")
        ax.set_xlabel("x (µm)" if xs is not None else "x (píxeles)")

    if cols is not None:
        for c in cols:
            ax.plot(ys, img[:, c], label=f"x={xs[c]:.0f}")
        ax.set_xlabel("y (µm)" if ys is not None else "y (píxeles)")

    ax.set_ylabel("Intensidad (u.a.)")
    ax.set_title(title)
    ax.legend()
    plt.tight_layout()
    plt.show()
# print the file contents
#print(file_contents)

def plot_map(img, xs, ys, rows=None, cols=None, title="", cmap="inferno"):
    """
    rows : None (todas) | int (una fila) | [r0, r1] (rango)
    cols : None (todas) | int (una col)  | [c0, c1] (rango)
    """
    # selección de filas y columnas
    if rows is None:
        rows = [0, img.shape[0] - 1]
    elif isinstance(rows, int):
        rows = [rows, rows]

    if cols is None:
        cols = [0, img.shape[1] - 1]
    elif isinstance(cols, int):
        cols = [cols, cols]

    crop = img[rows[0]:rows[1]+1, cols[0]:cols[1]+1]
    x_crop = xs[cols[0]:cols[1]+1]
    y_crop = ys[rows[0]:rows[1]+1]
    extent = [x_crop[0], x_crop[-1], y_crop[-1], y_crop[0]]

    fig, ax = plt.subplots(figsize=(6, 4))
    im = ax.imshow(crop, cmap=cmap, origin="upper", extent=extent)
    plt.colorbar(im, ax=ax, label="Intensidad (u.a.)")
    ax.set_xlabel("x (µm)")
    ax.set_ylabel("y (µm)")
    ax.set_title(title)
    plt.tight_layout()
    plt.show()

def plot_spectrum(wavelengths, grid, ix, iy, wl_min=None, wl_max=None):
    wavelengths = wavelengths.flatten()
    spec = grid[iy, ix, :]
    mask = np.ones(len(wavelengths), dtype=bool)
    if wl_min is not None: mask &= wavelengths >= wl_min
    if wl_max is not None: mask &= wavelengths <= wl_max

    fig, ax = plt.subplots(figsize=(6, 3))
    ax.plot(wavelengths[mask], spec[mask], lw=1.2)
    ax.set_xlabel("Longitud de onda (nm)")
    ax.set_ylabel("Intensidad (u.a.)")
    ax.set_title(f"Espectro en ({ix}, {iy})")
    plt.tight_layout()
    plt.show()
    
def plot_specs(spectra,*data, labels=None):
    dir_wv = r"C:\Users\leona\Desktop\ThermoUC"  ##Esto abre un archivo genérico de long. de onda
    file_wv = "wavelenghts_NO_BORRAR.csv"
    wavelengths = open_file(dir_wv, file_wv)
    #file_name = "raw_specturm.csv"
    #specs = open_file(directory_path, file_name)
    # create a figure and axis object
    fig, ax = plt.subplots()
    x=wavelengths
    # plot the data for each curve
    for i in range(len(data)):
        y = spectra[data[i]]
       
        if labels is None:
            ax.plot(x, y)
        else:
            ax.plot(x, y, label=labels[i])

    # set the labels for x and y axes
    ax.set_xlabel('Wavelength (nm)')
    ax.set_ylabel('Intensity (a. u.)')

    # set the title of the plot
    ax.set_title('Plot of Multiple Curves')

    # add a legend
    if labels is not None:
        ax.legend()

    # show the plot
    plt.show()
    

def plot_spec_lim(wavelengths, grid, ix, iy, wl_min=None, wl_max=None, vlines=None, title=""):
    spec = grid[iy, ix, :].flatten()
    mask = np.ones(len(wavelengths), dtype=bool)
    if wl_min is not None: mask &= wavelengths >= wl_min
    if wl_max is not None: mask &= wavelengths <= wl_max

    fig, ax = plt.subplots(figsize=(6, 3))
    ax.plot(wavelengths[mask], spec[mask], lw=1.2)

    if vlines is not None:
        for vl in vlines:
            ax.axvline(vl, color="gray", lw=1, linestyle="--", label=f"{vl} nm")

    ax.set_xlabel("Longitud de onda (nm)")
    ax.set_ylabel("Intensidad (u.a.)")
    ax.set_title(title if title else f"Espectro en ({ix}, {iy})")
    ax.legend()
    plt.tight_layout()
    plt.show()

    
def plot_2x2_panels(spectra,Tmap,Imap,panel4):
    # Create a 2x2 subplot grid
    fig, axs = plt.subplots(2, 2)
    # Call the function to generate a plot and place it in the first subplot
    ax = axs[0, 0]
    plot_specs(spectra,10)

    # Call the function again with different parameters and place the plot in the second subplot
    ax = axs[0, 1]
    plot_mapcurves(panel4)

    # Call the function again with different parameters and place the plot in the third subplot
    ax = axs[1, 0]
    colormap(Tmap)

    # Call the function again with different parameters and place the plot in the fourth subplot
    ax = axs[1, 1]
    colormap(Imap)

    # Add a main title
    fig.suptitle('Plots with Different Parameters in a 2x2 Grid')

    # Display the plot
    plt.show()

def correct_map(arr,N):
    # get the number of rows and columns of the array
    rows, cols = arr.shape
    new_arr = np.zeros((rows,cols+N))
    # iterate over the rows of the array
    for i in range(rows):
        # if the row is even, add N zeros to the beginning of the row
        if i % 2 == 0:
            #new_arr[i] = np.concatenate(([0]*N, arr[i]))
            new_arr[i] = np.concatenate((arr[i], [0]*N))           
        # if the row is odd, add N zeros to the end of the row
        else:
            new_arr[i] = np.concatenate(([0]*N, arr[i]))
            #new_arr[i] = np.concatenate((arr[i], [0]*N))
    #new_arr_cut=delete_columns(new_arr,N)
    num_cols = new_arr.shape[1]
    # slice array to remove first N columns
    new_arr_cut = new_arr[:, N:num_cols-N]
    return new_arr_cut  

def hystog(arr,bns):
#Flatten data
    arr_flat = arr.flatten()
    # create a histogram of the data
    plt.hist(arr_flat, bins=bns)
    plt.xlabel('Value')
    plt.ylabel('Frequency')
    plt.title('Histogram of Data')
    plt.show()
    
def statistic(data):
    # compute statistics on the data
    mean = np.mean(data)
    median = np.median(data)
    std = np.std(data)
    min_val = np.min(data)
    max_val = np.max(data)
    CV = (std / mean) * 100
    CV_str = "{:.2f}%".format(CV)
    # print the statistics
    print("Mean: ", mean)
    print("Median: ", median)
    print("Standard deviation: ", std)
    print("Minimum value: ", min_val)
    print("Maximum value: ", max_val)
    print("Coefficient of variation (CV): ",CV_str)
    
def drift_corr(mapa,transpose,drift,save,name):
    if transpose==True:
        map_corr=np.transpose(np.array(mapa)) #SOLO PARA BARRIDOS zgy
    else:
        map_corr=mapa
        
    testcorr=correct_map(map_corr,drift) 
    plt.imshow(testcorr, cmap="jet")
    plt.colorbar()
    #colormap(testcorr)
    
    if save==True:
        filename='\ '+str(name)+".png"
        plt.savefig(directory_TImap + filename, dpi=500)
    plt.show()
    #plt.imshow(ImapCut, cmap="jet")
    return(testcorr)
# Mismo que antes pero expresado en forma de función

def outliers_corr(Map,lim_inf,lim_sup):
    testcorr=np.array(Map)
    for j in range(len(testcorr)):
        for k in range(len(testcorr[0])):
        #print(element)
            if testcorr[j,k]>lim_sup or testcorr[j,k]<lim_inf:
                testcorr[j,k]=testcorr[j,k-1]
    return(testcorr)
    plt.imshow(testcorr, cmap="jet")
    plt.colorbar()
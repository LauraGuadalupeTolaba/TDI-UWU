import math
from math import log2

CRITERIO_PAR = 'par'
CRITERIO_IMPAR = 'impar'

def mensaje_a_bytearray(entrada):
    mat = [entrada[i:i+8] for i in range(0, len(entrada), 8)]
    return bytearray(int("".join(byte for byte in fila), 2) for fila in mat)

def esCorrectoParidad(criterio, representacion):
    esCorrecto = True
    bits = ''.join(format(byte, '08b') for byte in representacion) #convierto el bytearray en una cadenas de 0s y 1s
    cont1s = bits.count('1')

    if criterio == CRITERIO_PAR:
        if cont1s % 2 != 0:
            esCorrecto = False
    elif criterio == CRITERIO_IMPAR:
        if cont1s % 2 == 0:
            esCorrecto = False
    return esCorrecto

def mensajeOriginal_MatrizParidad(matrizParidad, criterio):
    mensaje = ""
    cantErroresFila = 0
    idx_error_fila = -1
    cantErroresCol = 0

    matriz = []
    #convierto en matriz de cadenas binarias para poder analizar las columnas
    for byte in matrizParidad:
        representacion = (format(byte, '08b'))
        matriz.append(representacion)

    # primero tengo que verificar el bit de paridad cruzada 
    bitsColParidad = ""
    for i in range(len(matriz)):
                bitsColParidad += matriz[i][7] #obtengo la columna de bits de paridad 
    cant1s_colParidad = bitsColParidad.count('1')
    cant1s_filaParidad = matriz[0].count('1')
    #cant1s_filaParidad = matriz[len(matriz)].count('1') #por si la fila de paridad es la ultima
    
    if ( criterio==CRITERIO_PAR and cant1s_colParidad % 2 == 0 and cant1s_filaParidad % 2 == 0) or (criterio==CRITERIO_IMPAR and  cant1s_colParidad % 2 != 0 and cant1s_filaParidad % 2 != 0): 
        # for i in range(len(matrizParidad)-1): # si LRC esta en la ultima fila
        for i in range(1,len(matrizParidad)): # si LRC esta en la primer fila
            if not esCorrectoParidad(criterio,bytearray([matrizParidad[i]])):
                cantErroresFila += 1
                idx_error_fila = i

        if cantErroresFila <= 1 : 
            
            for j in range(7):
                bits = ""
                for i in range(len(matriz)):
                    bits += matriz[i][j] #obtengo la columna de bits
                
                #no uso la funcion porque esta disenada para byte y la cantidad elementos del bytearray depende de la longitud de la cadena y podria ser mucho mayor a 8
                cont1s = bits.count('1')
                if (criterio == CRITERIO_PAR and cont1s % 2 != 0) or (criterio == CRITERIO_IMPAR and cont1s % 2 == 0):
                    cantErroresCol += 1
                    idx_error_columna = j
            
             #solo corrijo si hay EXACTAMENTE un error en fila y columna
            if cantErroresCol == 1: 
                #la interseccion entre la fila y columna de error me da la posicion del bit que tiene error
                correccion = matrizParidad[idx_error_fila]
                correccion ^= 1 << (7-idx_error_columna) #hago XOR del bit en la posicion idx_error_columna obteniendolo haciendo corrimientos (7 bits posibles - el bit a cambiar) desplazo el 1 hasta idx_error_columna y el XOR me da el contrario
                matrizParidad[idx_error_fila] = correccion
            
        if cantErroresFila <= 1 and cantErroresCol <= 1:
            #ahora si obtengo el mensaje si no habian errores o solo habia 1
            # for byte in matrizParidad[:-1]: #no considero la fila de LRC si esta en el final
            if cantErroresFila == 1:
                print(f"Se corrigió un error en la fila {idx_error_fila} y columna {idx_error_columna}")
            for byte in matrizParidad[1:]: #no considero la fila de LRC si esta en principio
                mensaje += chr(byte >> 1) #no considero el bit de paridad

    return mensaje

def muestra_mat_con_n_decimales(mat, n):
    for i in range(len(mat)):
        for j in range(len(mat[0])):
            print(f'{mat[i][j]:.{n}f}', end=" ")
        print()

def alfabeto_y_matriz(cadena):
    lista_alfabeto = list(set(cadena))
    lista_alfabeto.sort()
    lista_cant = [0 for _ in range(len(lista_alfabeto))]
    mat = [[0 for _ in range(len(set(cadena)))] for _ in range(len(set(cadena)))] # _ es que no se va a usar una variable

    for i in range(1, len(cadena)):
        lista_cant[lista_alfabeto.index(cadena[i-1])] += 1
        mat[lista_alfabeto.index(cadena[i])][lista_alfabeto.index(cadena[i-1])] += 1

    for i,fila in enumerate(mat):
        for j in range(len(fila)):
            if lista_cant[j] != 0:
                mat[i][j] /= lista_cant[j]

    return lista_alfabeto, mat

def p_salida(lista_priori, mat):
    cant_filas = len(mat)
    cant_col = len(mat[0])
    lista_p_salida = [0] * cant_col
    for i in range(cant_filas):
        for j in range(cant_col):
            lista_p_salida[j] += lista_priori[i] * mat[i][j]
    return lista_p_salida

def p_posteriori(lista_priori, mat):
    cant_filas = len(mat)
    cant_col = len(mat[0])
    lista_p_salida = p_salida(lista_priori, mat)
    mat_posteriori = [[0 for _ in mat[0]] for _ in mat]

    for i in range(cant_filas):
        for j in range(cant_col):
            mat_posteriori[i][j] = mat[i][j] * lista_priori[i] / lista_p_salida[j] if lista_p_salida[j] > 0 else 0

    return mat_posteriori

def entropia_posteriori(lista_priori, mat):
    cant_filas = len(mat)
    cant_col = len(mat[0])
    mat_posteriori = p_posteriori(lista_priori, mat)
    lista_entropia_posteriori = [0] * cant_col

    for i in range(cant_filas):
        for j in range(cant_col):
            lista_entropia_posteriori[j] += mat_posteriori[i][j] * math.log2(1/mat_posteriori[i][j]) if mat_posteriori[i][j] > 0 else 0

    return lista_entropia_posteriori

def equivocacion(lista_priori, mat):
    lista_p_salida = p_salida(lista_priori, mat)
    lista_entropia_posteriori = entropia_posteriori(lista_priori, mat)
    return sum(p * h for p, h in zip(lista_p_salida, lista_entropia_posteriori))

def perdida(lista_priori, mat):
    lista_entropia = [sum(p * math.log2(1/p) if p > 0 else 0 for p in fila) for fila in mat]
    return sum(p * h for p, h in zip(lista_priori, lista_entropia))

def entropia_priori(lista_priori):
    return sum((p * math.log2(1/p) if p > 0 else 0) for p in lista_priori)

def informacion_mutua(lista_priori, mat):
    return entropia_priori(lista_priori) - equivocacion(lista_priori, mat)

def p_priori(entrada):
    alfabeto = sorted(set(entrada))
    lista_priori = [0 for _ in range(len(alfabeto))]
    total = 0
    
    for car in entrada:
        lista_priori[alfabeto.index(car)] += 1
        total += 1

    return [cant/total for cant in lista_priori]

def capacidad_BSC(mat, paso):
    p = 0
    info_max = -1

    while p < 1:
        info_mutua = informacion_mutua([p, 1-p], mat)
        if info_max < info_mutua:
            info_max = info_mutua
            p_max = p
        p += paso

    return info_max, [p_max, 1-p_max]

def muestra_lista_con_n_decimales(lista, n):
    elementos = [f"{x:.{n}f}" for x in lista]
    print("[" + ", ".join(elementos) + "]")

def probabilidad_error(lista_priori, mat):
    cant_filas = len(mat)
    cant_col = len(mat[0]) 
    p_error = 0
    lista_p_salida = p_salida(lista_priori, mat)

    for j in range(cant_col):
        posteriori = [] # Probabilidades a-posteriori de una columna/salida

        for i in range(cant_filas):
            if lista_p_salida[j] > 0:
                posteriori.append((lista_priori[i] * mat[i][j]) / lista_p_salida[j])
            else:
                posteriori.append(0)

        p_error += lista_p_salida[j] * (1 - max(posteriori))

    return p_error

def verifica_fuente_con_memoria(mat, tol):
    con_memoria = False
    i = 0

    while i<len(mat) and not con_memoria:
        if max(mat[i]) - min(mat[i]) > tol:
            con_memoria = True
        else:
            i += 1

    return con_memoria

def entropia(lista):
    return sum((p * log2(1/p)) for p in lista if p>0)

def matriz(entrada, salida):
    mat = [[0 for _ in range(len(set(salida)))] for _ in range(len(set(entrada)))]
    alfabeto_entradas = sorted(set(entrada))
    alfabeto_salidas = sorted(set(salida))
    cont = [0 for _ in range(len(alfabeto_entradas))]

    for e, s in zip(entrada, salida):
        fila = alfabeto_entradas.index(e)
        columna = alfabeto_salidas.index(s)
        mat[fila][columna] += 1
        cont[fila] += 1

    return [[mat[i][j]/cont[i] for j in range(len(mat[0]))] for i in range(len(mat))]

def vector_estacionario(mat, tol):
    n = len(mat)
    vec_act = [1.0 / n] * n
    sigue = True

    while sigue:
        vec_ant = vec_act
        vec_act = [sum((m * v) for m, v in zip(mat[i], vec_ant)) for i in range(len(mat))]

        j = 0
        while j < len(vec_act)  and   abs(vec_act[j] - vec_ant[j]) <= tol:
            j += 1

        sigue = j != len(vec_act)

    return vec_act

def entropia_matriz(mat, tol):
    vec_est = vector_estacionario(mat, tol)
    mat = list(zip(*mat))
    return sum(vec_est[i] * sum(p * log2(1 / p) for p in [fila[i] for fila in mat] if p > 0) for i in range(len(mat)))

def cadena_a_binario_paridad_par(cadena):
    cadena_binario = ""
    cant_1s_horizontal = [0] * 8
    paridad_horizontal = []

    for car in cadena:
        car = ord(car)
        paridad = car.bit_count() % 2
        byte = car << 1 | paridad
        byte = bin(byte)[2:] # format(byte, '08b') devuelve un string que representa 8 bits rellenando con cero
        cadena_binario += byte

        for i, bit in enumerate(byte[:-1]):
            cant_1s_horizontal[i] += int(bit)

    paridad_horizontal = [cant % 2 for cant in cant_1s_horizontal[:-1]]
    paridad_horizontal.append(sum(paridad_horizontal) % 2)

    cadena_binario = "".join(map(str, paridad_horizontal)) + cadena_binario
    return cadena_binario

def mensaje_a_binario(mensaje):
    resultado = ""
    for car in mensaje:
        resultado += bin(ord(car))[2:]
    return resultado

salida = "000010011111111011010111"

# ------------------------- Inciso a) -------------------------
print("-" * 20, "Inciso a)", "-" * 20)

mensaje_bytearray = mensaje_a_bytearray(salida)
mensaje_decodificado = mensajeOriginal_MatrizParidad(mensaje_bytearray, CRITERIO_PAR)

print("Mensaje decodificado:", mensaje_decodificado)

# ------------------------- Inciso b) -------------------------
print("\n" + "-" * 20, "Inciso b)", "-" * 20)

entrada = cadena_a_binario_paridad_par(mensaje_decodificado)
mat = matriz(entrada, salida)

print("Entrada:", entrada)
print("Salida: ", salida)
muestra_mat_con_n_decimales(mat, 4)

# ------------------------- Inciso c) -------------------------
print("\n" + "-" * 20, "Inciso c)", "-" * 20)

capacidad, lista_priori = capacidad_BSC(mat, 0.001)

print("Probabilidades a-priori que maximizan la información mutua:", end=' ')
muestra_lista_con_n_decimales(lista_priori, 4)
print(f"Equivocación: {equivocacion(lista_priori, mat):.{4}f}")
print(f"Pérdida: {perdida(lista_priori, mat):.{4}f}")
print(f"Información mutua: {informacion_mutua(lista_priori, mat):.{4}f}")

# ------------------------- Inciso d) -------------------------
print("\n" + "-" * 20, "Inciso d)", "-" * 20)

print(f"Capacidad del canal: {capacidad:.{4}f}")
print(f"Probabilidad de error: {probabilidad_error(lista_priori, mat):.{4}f}")

# ------------------------- Inciso e) -------------------------
print("\n" + "-" * 20, "Inciso e)", "-" * 20)

lista_a, mat_trans = alfabeto_y_matriz(mensaje_a_binario(mensaje_decodificado))

muestra_mat_con_n_decimales(mat_trans, 4)
print("La fuente tiene memoria:", verifica_fuente_con_memoria(mat_trans, 0.001))

# ------------------------- Inciso f) -------------------------
print("\n" + "-" * 20, "Inciso f)", "-" * 20)

print(f"Entropia: {entropia_matriz(mat_trans, 0.00001):.{4}f}")
import math
from math import log2

CRITERIO_PAR = 'par'
CRITERIO_IMPAR = 'impar'

def alfabeto_y_probabilidades(texto):
    lista_alfabeto = list(set(texto))
    lista_alfabeto.sort()
    lista_cant = [0] * len(lista_alfabeto)

    for simbolo in texto:
        lista_cant[lista_alfabeto.index(simbolo)] += 1 # index devuelde el indice donde se encuentra un elemento de una lista
            
    total = sum(lista_cant)
    lista_p = [cant/total for cant in lista_cant]
    return lista_alfabeto, lista_p

def muestra_lista_con_n_decimales(lista, n):
    elementos = [f"{x:.{n}f}" for x in lista]
    print("[" + ", ".join(elementos) + "]")

def entropia(lista):
    return sum((p * log2(1/p)) for p in lista if p>0)

def huffman(lista_p):
    lista_cod = ["" for _ in lista_p]
    aux = [[p, [i]] for i, p in enumerate(lista_p)]
    aux.sort(reverse=True)

    while len(aux) > 1: # aux[-1][0] != 1
        for i in aux[-1][1]:
            lista_cod[i] = "0" + lista_cod[i]

        for i in aux[-2][1]:
            lista_cod[i] = "1" + lista_cod[i]

        aux[-2][0] += aux[-1][0]
        aux[-2][1] += aux[-1][1]
        aux.pop()
        aux.sort(reverse=True)
	
    return lista_cod

def codificar(mensaje, alfabeto, lista_cod):
	mensaje_codificado = ""
	diccionario_alfabeto_codigos = dict(zip(alfabeto, lista_cod))
	for caracter in mensaje:
		mensaje_codificado += diccionario_alfabeto_codigos[caracter]

	resto = (8 - (len(mensaje_codificado) + 3) % 8) % 8
	'''
	agrego 3 (3 bits representan del 0 al 7 que es el resto) porque son la cantidad de bits que uso para guardar el resto que luego voy a guardar al principio del bytearray
	(len(mensaje_codificado) + 3) % 8 es la cantidad de 0's que me sobran
	(8 - (len(mensaje_codificado) + 3) % 8) es la cantidad de 0's que tengo que agregar para completar el ultimo byte
	el segundo % 8 es por si lo anterior me da 0 % 8 y eso da 8 en vez de 0 por lo que ahi vuelvo a hacer el % 8 y da 0
	'''
	mensaje_codificado += "0" * resto

	bits = bin(resto)[2:].zfill(3)
	'''
	bin pasa a binario y lo escribe en un string empezando por 0b
	Con el [2:] le saco el 0b
	zfill(3) completa los 3 bits con ceros a la izquierda. Por ejemplo si tengo 10, te lo pasa a 010 para que siempre sean 3 bits
	'''

	mensaje_codificado = bits + mensaje_codificado
	return  bytearray(int(mensaje_codificado[i : i+8], 2) for i in range(0, len(mensaje_codificado), 8))

def tasa_compresion(mensaje, mensaje_codificado):
    # Tamaño original en bits
    original_bits = len(mensaje) * 8

    # Reconstruyo el string binario del mensaje_codificado
    binario = "".join(bin(byte)[2:].zfill(8) for byte in mensaje_codificado) # zfill(8) asegura que cada byte se represente con 8 bits

    # Los primeros 3 bits guardan el 'resto' (cantidad de ceros de padding)
    resto = int(binario[:3], 2)

    # Tamaño comprimido real = total_bits - 3 bits de cabecera - resto de padding
    comprimido_bits = len(binario) - 3 - resto

    return original_bits / comprimido_bits

def probabilidades_extension(lista_p, n):
    if n>1:
        lista_aux = probabilidades_extension(lista_p, n-1)
        res_p = [a * b for a in lista_aux for b in lista_p]
        return res_p
    else:
        return lista_p

def f_longitudes(lista_cod):
    return [len(cod) for cod in lista_cod]

def longitud_media(lista_cod, lista_p):
    lista_long = f_longitudes(lista_cod)
    return sum(p*l for p,l in zip(lista_p, lista_long))

def entropia_baseR(lista_cod, lista_p):
    r = len(set("".join(lista_cod)))
    return sum((p * math.log(1/p, r)) for p in lista_p if p > 0)

def f_rendimiento(lista_cod, lista_p, orden_extension=1):
    return orden_extension * entropia_baseR(lista_cod, lista_p) / longitud_media(lista_cod, probabilidades_extension(lista_p, orden_extension))

def f_redundancia(lista_cod, lista_p, orden_extension=1):
    return 1 - orden_extension * entropia_baseR(lista_cod, lista_p) / longitud_media(lista_cod, probabilidades_extension(lista_p, orden_extension))

def verifica_shannon_fano(lista_cod, lista_p, n):
    lista_p_extension = probabilidades_extension(lista_p, n)
    h = entropia_baseR(lista_cod, lista_p)
    l = longitud_media(lista_cod, lista_p_extension)
    return h <= l/n and l/n < h + 1/n

def extension(alfabeto, lista_p, n):
    if n>1:
        alfabeto_aux, lista_aux = extension(alfabeto, lista_p, n-1)
        res_alf = [a + b for a in alfabeto_aux for b in alfabeto]
        res_p = [a * b for a in lista_aux for b in lista_p]
        return res_alf, res_p
    else:
        return alfabeto, lista_p

# -------------------------------------------------------------
# ------------------------ Ejercicio 1) -----------------------
# -------------------------------------------------------------
print("-" * 51)
print("-" * 19, "Ejercicio 1)", "-" * 18)
print("-" * 51)

mensaje = "LJMMJLMJLJJMLMMLLKJL"
decimales = 4

# ------------------------- Inciso a) -------------------------
print("\n" + "-" * 20, "Inciso a)", "-" * 20)

lista_a, lista_p = alfabeto_y_probabilidades(mensaje)

print("Alfabeto:", lista_a)
muestra_lista_con_n_decimales(lista_p, decimales)
print(f"Entropia: {entropia(lista_p):.{decimales}f}")

# ------------------------- Inciso b) -------------------------
print("\n" + "-" * 20, "Inciso b)", "-" * 20)

lista_cod = huffman(lista_p)

print("Código óptimo:", lista_cod)

# ------------------------- Inciso c) -------------------------
print("\n" + "-" * 20, "Inciso c)", "-" * 20)

mensaje_codificado = codificar(mensaje, lista_a, lista_cod)

print("Tasa de compresión:", tasa_compresion(mensaje, mensaje_codificado))

# ------------------------- Inciso d) -------------------------
print("\n" + "-" * 20, "Inciso d)", "-" * 20)

lista_a_ext, lista_p_ext = extension(lista_a, lista_p, 3)
lista_cod_ext = huffman(lista_p_ext)

print("Alfabeto de la extensión de orden 3:", lista_a_ext)
print("Código óptimo para la extensión de orden 3:", lista_cod_ext)
print("Probabilidades de la extensión de orden 3:", end=" ")
muestra_lista_con_n_decimales(lista_p_ext, decimales)

# ------------------------- Inciso e) -------------------------
print("\n" + "-" * 20, "Inciso e)", "-" * 20)

print(f"Longitud media: {longitud_media(lista_cod, lista_p):.{decimales}f}")
print(f"Longitud media de la extensión: {longitud_media(lista_cod_ext, lista_p_ext):.{decimales}f}\n")

print(f"Rendimiento: {f_rendimiento(lista_cod, lista_p):.{decimales}f}")
print(f"Rendimiento de la extensión: {f_rendimiento(lista_cod_ext, lista_p, 3):.{decimales}f}\n")

print(f"Redundancia: {f_redundancia(lista_cod, lista_p):.{decimales}f}")
print(f"Redundancia de la extensión: {f_redundancia(lista_cod_ext, lista_p, 3):.{decimales}f}")

# ------------------------- Inciso f) -------------------------
print("\n" + "-" * 20, "Inciso f)", "-" * 20)

print("Cumple el primer teorema de Shannon-Fano:", verifica_shannon_fano(lista_cod, lista_p, 1))
print("Cumple el primer teorema de Shannon-Fano:", verifica_shannon_fano(lista_cod_ext, lista_p, 3))


# -------------------------------------------------------------
# ----------------------- Explicaciones -----------------------
# -------------------------------------------------------------

'''
--------------------------- Inciso a) -------------------------
Explicación del procedimiento de obtensión del alfabeto y las probabilidades de sus simbolos:
- Identifiqué todos los símbolos distintos que aparecen en la cadena y los ordené obteniendo el alfabeto fuente.
- Recorrí el mensaje y acumulé la frecuencia de aparición de cada símbolo.
- Transformé las frecuencias en probabilidades dividiendolas por la longitud total del mensaje.
- De esta forma obtuve el alfabeto ordenado junto con la lista de probabilidades correspondientes en el mismo orden.

--------------------------- Inciso b) -------------------------
Explicación del procedimiento de obtención del código binario óptimo:
- Utilicé el algoritmo de Huffman que es un método de obtención de un código binario instantaneo óptimo a partir de las probabilidades de los símbolos.

Algoritmo de Huffman:
- Parte de un conjunto de nodos, cada uno asociado a una probabilidad y a los símbolos que representa (al principio solo a un símbolo).
- Se ordenan los nodos de mayor a menor probabilidad.
- En cada paso se seleccionan los dos nodos de menor probabilidad y se unen en un nodo padre cuya probabilidad es la suma de ambas.
- A los símbolos del primer nodo se les antepone un bit (en este caso 0) y a los del segundo otro bit (en este caso 1).
- Se repite la fusión hasta que todos los símbolos forman parte de un único nodo, momento en el cual cada símbolo tiene asociada su palabra código.
- El resultado es el código de Huffman correspondiente, con longitudes de palabra acordes a las probabilidades, es decir, palabras más cortas para los símbolos más probables.

--------------------------- Inciso c) -------------------------
Explicación del procedimiento de codificación y cálculo de la tasa de compresión:
Primero codifiqué el mensaje de la siguiente forma:
- Sustituí cada carácter por la palabra código que le corresponde según el código, concatenando todas las palabras en un único mensaje.
- Para poder guardar todo en bytes fue necesario que la longitud total fuera múltiplo de ocho; entonces calculé cuántos ceros de relleno se requierían y los añadí al final.
- Reservé los tres primeros bits del mensaje final para codificar el número de ceros de relleno añadidos, lo que me permité recuperarlos en la decodificación (en este caso no decodifiqué).
- Finalmente, dividí el mensaje en bloques de ocho bits y convertí cada uno a un entero para formar el `bytearray`.

Luego, calculé la tasa de compresión de la siguiente forma:
- Calculo el tamaño original como 8 veces la longitud del texto, ya que cada caracter ocupa 8 bits.
- Reconstruyo el mensaje binario del `bytearray` y extraigo los 3 bits iniciales que indican la cantidad de ceros añadidos.
- Resto esos 3 bits de cabecera y la cantidad de ceros añadidos para obtener el tamaño comprimido real en bits.
- Devuelvo la división entre el tamaño original y comprimido.

--------------------------- Inciso d) -------------------------
Explicación del procedimiento de obtención del código binario óptimo para la extensión de orden 3:
Primero obtuve las probabilidades de la extensión de orden 3 a partir de las probabilidades de los símbolos calculada anteriormente de la siguiente forma:
- Obtuve recursivamente las probabilidades del orden anterior (para el orden 1 son las originales).
- Y luego construí todas las combinaciones posibles multiplicando cada probabilidad del orden anterior por cada probabilidad base (de orden 1) obteniendo las probabilidades de la extensión de orden 3.

Luego apliqué el algoritmo de Huffman con estas nuevas probabilidades para obtener el código binario óptimo para la extensión de orden 3.
EL procedimiento del algoritmo de Huffman es igual que el explicado anteriormente, pero ahora con las probabilidades de la extensión de orden 3.

--------------------------- Inciso e) -------------------------
Explicación del procedimiento de cálculo de la longitud media, rendimiento y redundancia:
Aclaración: los procedimientos son los mismos sin importar si es para la extensión o no, lo único que cambia son las probabilidades que se usan para calcular la longitud media.

Longitud media:
- Obtuve las longitudes de cada palabra.
- Multipliqué cada longitud por la probabilidad correspondiente y sumé todo.
- Devolví la longitud media esperada por símbolo.

Rendimiento:
- Obtuve la entropía de la fuente con la base adecuada (base del logaritmo = longitud del alfabeto código).
- Calculé la longitud media (explicado anteriormente) para el orden de la extensión (1 o 3 en este caso).
- Finalmente, calculé la división entre la entropía y la longitud media resultando el rendimiento.

Redundancia:
- Lo calculé como 1 - el rendimiento calculado anteriormente.

--------------------------- Inciso f) -------------------------
Explicación del procedimiento de verificación del primer teorema de Shannon-Fano:
Aclaración: los procedimientos son los mismos sin importar si es para la extensión o no, lo único que cambia son las probabilidades que se usan para calcular la longitud media.

- Calculé las probabilidades del alfabeto extendido de orden n (1 0 3 en este caso). El proceso ya esta explicado.
- Calculé la entropía con la base apropiada y la longitud media de la extensión o no (procedimiento ya explicado).
- Comprobé si se cumplía h <= L/n < h + 1/n, que es la condición del primer teorema Shannon Fano.
'''


# -------------------------------------------------------------
# ------------------------- Análisis --------------------------
# -------------------------------------------------------------

'''
--------------------------- Inciso a) -------------------------
Análisis del alfabeto y las probabilidades de sus simbolos:
- El alfabeto fuente es de 4 símbolos: ['J', 'K', 'L', 'M'].
- Las probabilidades de cada símbolo son [0.3, 0.05, 0.35, 0.3] respectivamente siendo la 'L' el símbolo con una mayor probabilidad de aparición.

--------------------------- Inciso b) -------------------------
Análisis del código binario óptimo:
- El código binario óptimo obtenido es: ['111', '110', '0', '10'].
- El símbolo 'L' que es el más probable tiene la palabra código más corta (0) y el símbolo 'K' que es el menos probable tiene la palabra código más larga (110), lo cual es consistente con la idea de que los símbolos más probables deben tener palabras código más cortas para minimizar la longitud media.
- 'J' y 'M' tienen la misma probabilidad pero 'M' tiene una palabra código más corta (10) que 'J' (111) debido a que el código no debe tener prefijos para así ser instantaneo.

--------------------------- Inciso c) -------------------------
Análisis de la codificación y tasa de compresión:

- Que la tasa de compresión valga 4 significa que el mensaje codificado ocupa 4 veces menos espacio que el mensaje original.
- Este es un buen resultado ya que se logró reducir significativamente el tamaño del mensaje, lo que implica que se puede almacenar y transmitir de manera más eficiente.
- Si el resultado hubiera sido cercano a 1, significaría que no se logró una compresión significativa y el mensaje codificado ocuparía casi el mismo espacio que el original, lo cual no sería tan beneficioso.
- Si el resultado hubiera sido igual a 1 significaría que el mensaje codificado ocupa exactamente el mismo espacio que el original, lo cual indicaría que no se logró ninguna compresión.
- Y si el resultado hubiera sido menor a 1 significaría que el mensaje codificado ocupa más espacio que el original, lo cual sería un resultado negativo ya que se estaría aumentando el tamaño del mensaje en lugar de reducirlo.

--------------------------- Inciso d) -------------------------
Análisis del código binario óptimo para la extensión de orden 3:

Cómo el código es bastante más largo para analizarlo completo, muestro un ejemplo con dos símbolos de la extensión:
- 'JJJ' tiene una probabilidad de 0.027 y una palabra código 00011 y JKK tiene una probabilidad de 0.0008 y una palabra código de 00010111011, lo cual es consistente con la idea de que los símbolos más probables deben tener palabras código más cortas para minimizar la longitud media.

--------------------------- Inciso e) -------------------------
Análisis de la longitud media, rendimiento y redundancia:

Sin extensión:
- La longitud media me dio 2, lo cual es coherente con la longitud de las palabras código que rondan entre 1 y 3 bits.
- El rendimiento mide qué tan cerca está el código de alcanzar el límite teórico de compresión sin pérdida establecido por el Primer Teorema de Shannon. En este caso el rendimiento me dio 0.8942, lo que indica que el código es bastante eficiente pero aún hay margen de mejora.
- La redundandia mide el exceso de bits que el código utiliza por encima del mínimo teórico. En este caso el 11.58% de los bits transmitidos no aportan información nueva.

Extensión de orden 3:
- La longitud media me dio 5.3835, lo cual también es coherente con las palabras código que obtuve.
- El rendimiento me dio 0.9966, lo que me dice que casi todos los bits (el 99.66%) transmitidos aporta información útil.
- La redundancia me dio 0.0034, lo que me dice que solo el 0.34% de los bits transmitidos no aporta información nueva, lo cual es un muy buen resultado.

Comparación entre la extensión de orden 3 y sin extensión:
- La longitud media de la extensión de orden 3 es mayor que la longitud media sin extensión, como es de esperar, ya que las palabras código de la extensión son más largas.
- El rendimiento de la extensión de orden 3 es mayor que el rendimiento sin extensión, lo cual es esperado ya que la extensión permite aprovechar mejor las probabilidades de los símbolos compuestos, acercándose más a la entropía de la fuente. 
- La redundancia de la extensión de orden 3 es menor que la redundancia sin extensión, lo cual es esperado ya que la extensión permite reducir la cantidad de bits redundantes necesarios para representar los símbolos, acercándose más a la eficiencia óptima.

--------------------------- Inciso f) -------------------------
Análisis de la verificación del primer teorema de Shannon:
- Ambos códigos cumplen el primer teorema de Shannon, lo que era de esperar ya que se obtuvieron utilizando el algoritmo de Huffman, que otorga códigos óptimos.
'''


def p_priori(entrada):
    alfabeto = sorted(set(entrada))
    lista_priori = [0 for _ in range(len(alfabeto))]
    total = 0
    
    for car in entrada:
        lista_priori[alfabeto.index(car)] += 1
        total += 1

    return [cant/total for cant in lista_priori]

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

def muestra_mat_con_n_decimales(mat, n):
    for i in range(len(mat)):
        for j in range(len(mat[0])):
            print(f'{mat[i][j]:.{n}f}', end=" ")
        print()

def sin_ruido(mat):
    cant_filas = len(mat)
    cant_col = len(mat[0])

    for j in range(cant_col):
        cont = 0
        for i in range(cant_filas):
            cont += int(mat[i][j] > 0)
            if cont > 1:
                return False
            
    return True

def es_determinante(mat):
    cant_filas = len(mat)
    cant_col = len(mat[0])

    for i in range(cant_filas):
        cont = 0
        for j in range(cant_col):
            cont += int(mat[i][j] > 0)
            if cont > 1:
                return False
            
    return True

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

def verifica_columnas_reduccion_sufuciente(mat, c1, c2):
    cant_filas = len(mat)
    i = 0
    const = None

    while i < cant_filas and const is None:
        if mat[i][c2] > 0:
            const = mat[i][c1] / mat[i][c2]
        else:
            if mat[i][c1] > 0:
                return False
        i += 1

    if const is not None:
        for i in range(cant_filas):
            if mat[i][c1] != mat[i][c2] * const:
                return False
        
    return True

def matriz_determinante(mat, c1, c2):
    mat_det = [[0 for _ in mat[0][:-1]] for _ in mat[0]]
    cant_filas = len(mat_det)
    col = 0

    for i in range(cant_filas):
        if i == c2:
            mat_det[i][c1] = 1
        else:
            mat_det[i][col] = 1
            col += 1

    return mat_det

def matriz_serie(mat1, mat2):
    mat = [[0 for _ in mat2[0]] for _ in mat1]
    cant_filas = len(mat)
    cant_col = len(mat[0])

    mat2 = list(zip(*mat2))

    for i in range(cant_filas):
        for j in range(cant_col):
            mat[i][j] = sum(m1 * m2 for m1, m2 in zip(mat1[i], mat2[j]))

    return mat

def matriz_reducida(mat):
    cant_filas = len(mat)
    cant_col = len(mat[0])
    mat_serie = mat.copy()
    reducible = True

    while reducible:
        i = 0
        while i < len(mat_serie[0]):
            j = i + 1
            while j < len(mat_serie[0]):
                if verifica_columnas_reduccion_sufuciente(mat_serie, i, j):
                    mat_det = matriz_determinante(mat_serie, i, j)
                    mat_serie = matriz_serie(mat_serie, mat_det)
                    i = j = cant_filas + cant_col # Es solo para que salga de los whiles
                j += 1
            i += 1

        if i == len(mat_serie[0]) and j == len(mat_serie[0]):
            reducible = False

    return mat_serie

def es_uniforme(mat):
    primer_fila = sorted(mat[0])
    for fila in mat:
        if sorted(fila) != primer_fila:
            return False
    return True

def capacidad(mat):
    capacidad = None

    if es_determinante(mat):
        capacidad = math.log2(len(mat[0]))
    else:
        if sin_ruido(mat):
            capacidad = math.log2(len(mat))
        else:
            if es_uniforme(mat):
                capacidad = math.log2(len(mat[0])) - sum(p * math.log2(1/p) for p in mat[0] if p > 0)
    
    return capacidad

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

# -------------------------------------------------------------
# ------------------------ Ejercicio 2) -----------------------
# -------------------------------------------------------------
print("\n\n" + "-" * 51)
print("-" * 19, "Ejercicio 2)", "-" * 18)
print("-" * 51)

entrada = "10100000101011101001111110011001"
salida = "QQPQQPPQQQPQRRRQSPQSQRQSQQPSQQPP"

# ------------------------- Inciso a) -------------------------
print("\n" + "-" * 20, "Inciso a)", "-" * 20)

lista_priori = p_priori(entrada)
mat = matriz(entrada, salida)

print("Probabilidades a priori:", end=" ")
muestra_lista_con_n_decimales(lista_priori, decimales)

print("Matriz de probabilidades condicionales:")
muestra_mat_con_n_decimales(mat, decimales)

# ------------------------- Inciso b) -------------------------
print("\n" + "-" * 20, "Inciso b)", "-" * 20)

print("El canal es sin ruido:", sin_ruido(mat))
print("El canal es determinante:", es_determinante(mat))

# ------------------------- Inciso c) -------------------------
print("\n" + "-" * 20, "Inciso c)", "-" * 20)

print(f"Equivocación: {equivocacion(lista_priori, mat):.{decimales}f}")
print(f"Pérdida: {perdida(lista_priori, mat):.{decimales}f}")
print(f"Información mutua: {informacion_mutua(lista_priori, mat):.{decimales}f}")

# ------------------------- Inciso d) -------------------------
print("\n" + "-" * 20, "Inciso d)", "-" * 20)

mat_reducida = matriz_reducida(mat)

muestra_mat_con_n_decimales(mat_reducida, decimales)

# ------------------------- Inciso e) -------------------------
print("\n" + "-" * 20, "Inciso e)", "-" * 20)

capacidad, lista_p = capacidad_BSC(mat, 0.001)
print(f"Capacidad del canal: {capacidad:.{decimales}f}")
print(f"Probabilidades a-priori para la capacidad:", end=" ")
muestra_lista_con_n_decimales(lista_p, decimales)
print(f"Probabilidad de error: {probabilidad_error(lista_priori, mat):.{decimales}f}")

# ------------------------- Inciso f) -------------------------
print("\n" + "-" * 20, "Inciso f)", "-" * 20)

mensaje_bytearray = mensaje_a_bytearray(entrada)
mensaje_decodificado = mensajeOriginal_MatrizParidad(mensaje_bytearray, CRITERIO_PAR)

print("Mensaje decodificado:", mensaje_decodificado)


# -------------------------------------------------------------
# ----------------------- Explicaciones -----------------------
# -------------------------------------------------------------

'''
--------------------------- Inciso a) -------------------------
Explicación del procedimiento de obtención de las probabilidades a-priori:
- Obtuve el alfabeto de entrada y lo ordené.
- Recorrí el texto contando cuántas veces aparece cada símbolo y contando la cantidad total de caracteres.
- Dividí cada frecuencia por la longitud total de la cadena.
- Obtuve una lista de probabilidades en el mismo orden que el alfabeto.

Explicación del procedimiento de obtención de la matriz de probabilidades condicionales:
- Obtuve los alfabetos ordenados de entrada y salida.
- Inicialicé una matriz de ceros con filas para cada símbolo de entrada y columnas para cada símbolo de salida.
- Recorrí ambas secuencias de forma paralela y fuí sumando recuentos en la celda correspondiente (en la matriz) a cada par observado y conté la cantidad de ocurrencias por símbolo de entrada.
- Normalicé cada fila dividiéndola por la cantidad de ocurrencias de su símbolo de entrada correspondiente para obtener las probabilidades condicionales.
- Obtuve la matriz resultante, que representa las P(salida/entrada).

--------------------------- Inciso b) -------------------------
Explicación del procedimiento de verificación de si el canal es sin ruido y/o determinante:

Sin ruido:
- Para cada columna conté las probabilidades positivas.
- Si llega a dos en alguna columna tiene ruido, de lo contrario no tiene. En este caso, al contar más de una probabilidad positiva en una columna, se concluye que el canal tiene ruido.

Determinante:
- Para cada fila conté las probabilidades positivas.
- Si llega a dos en alguna fila no es determinante, de lo contrario es determinante. En este caso, al contar más de una probabilidad positiva en una fila, se concluye que el canal no es determinante.

--------------------------- Inciso c) -------------------------
Explicación del procedimiento de cálculo de la equivocación, pérdida e información mutua:

Equivocación:
- Calculé las probabilidades de salida y las entropías a-posteriori por cada salida. Luego explico cómo calculé esto.
- Multipliqué cada entropía por la probabilidad de su salida y sumé todo.
- El resultado es la equivocación H(A/B).

Pérdida:
- Para cada entrada de la matriz del canal calculé las entropías.
- Multipliqué cada valor por la probabilidad a-priori correspondiente.
- Sumé todos los productos para obtener la perdida H(B/A).

Información mutua:
- Obtengo la entropia a-priori y la equivocacion y las resto.

Probabilidades de salida:
- Partiendo de la matriz de transición y las probabilidades a-priori, para cada columna (salida) de la matriz, calculé la sumatoria de todas las probabilidades condicionales (de esa columna) por sus probabilidades a-priori correspondientes, obteniendo las probabilidades de salida.

Entropías a-posteriori:
- Obtuve la matriz de probabilidades a-posteriori. Luego explico cómo.
- Para cada salida calculé la entropía (p * log2(1/p)) usando las probabilidades a-posteriori obtenidas.

Matriz de probabilidades a-posteriori:
- Calculé las probabilidades de salida de cada símbolo (explicado anteriormente).
- Para cada combinación de entrada y salida apliqué P(entrada/salida) = P(salida/entrada) * P(entrada) / P(salida), evitando divisiones por cero y guardandolas en una nueva matriz.
- Esa matriz que obtuve es la de probabilidades a-posteriori.

--------------------------- Inciso d) -------------------------
Explicación del procedimiento de reducción de la matriz del canal:
- Pruebé combinaciones de columnas hasta encontrar una posible reducción (dos columnas que son combinación lineal entre ellas), luego obtuve su matriz determinante e hice una multiplicación matricial entre la matriz original y la determinante, obteniendo la matriz reducida. Este proceso lo repití hasta cubrir todas las combinaciones de columnas posibles (de esta forma se hacen todas las reducciones posibles). En este caso se hicieron dos reducciones.

--------------------------- Inciso e) -------------------------
Explicación del procedimiento de cálculo de la capacidad del canal y la probabilidad de error:

Capacidad del canal:
- Utilicé la fromula para un canal BSC.
- Inicialicé p (probabilidad) en 0 y avancé en pasos de 0.001 hasta llegar a p=1.
- Para cada valor de p calculé la información mutua del canal buscando la máxima.
- Guardé la máxima información obtenida y el valor de p que la produce.
- Así obtuve la capacidad (información mutua máxima) y la distribución de probabilidad correspondiente.

Probabilidad de error:
- Calculé las probabilidades de las salidas del canal.
- Para cada salida, obtuve las probabilidades a-posteriori de todas las entradas.
- La probabilidad de error condicional es 1 menos la mayor probabilidad a-posteriori de esa salida.
- Multipliqué cada una de esas probabilidades condicionales por la probabilidad de la salida correspondiente y sumé todo obteniendo la probabilidad global de error.

--------------------------- Inciso f) -------------------------
Explicación del procedimiento de decodificación del mensaje utilizando la matriz de paridad:
- Convertí el mensaje de entrada en un `bytearray` para poder analizarlo.
- Construí una matriz de bits a partir del bytearray y verifiqué primero la coherencia de los bits de paridad cruzada (fila y columna de control).
- Revicé la paridad de cada fila y columna para detectar si existía un error, en este caso encontré uno, localicé su posición mediante la intersección entre la fila y la columna con paridad incorrecta.
- Corregí ese bit usando una operación XOR.
- Finalmente, reconstruí el mensaje original extrayendo cada byte sin su bit de paridad.
'''


# -------------------------------------------------------------
# ------------------------- Análisis --------------------------
# -------------------------------------------------------------

'''
--------------------------- Inciso a) -------------------------
Análisis de las probabilidades a-priori:
- El símbolo 1 es el que mayor probabilidad de aparición tiene con p = 0.5312.

--------------------------- Inciso b) -------------------------
Análisis de si el canal es sin ruido y/o determinante:
- El canal no es sin ruido, ya que hay columnas con más de una probabilidad positiva, lo que indica que una misma salida puede ser causada por más de una entrada, es decir, que el canal tiene ruido.
- El canal no es determinante, ya que hay filas con más de una probabilidad positiva, lo que indica que una misma entrada puede producir más de una salida.

--------------------------- Inciso c) -------------------------
Análisis de la equivocación, pérdida e información mutua:

Información mutua: mide cuánta información comparten A y B, es decir, cuánto saber una reduce la incertidumbre sobre la otra.
- Solo 0.2814 bits se transmiten de forma efectiva a través del canal.
- Es muy poca información en relación a la equivocación y perdida. Esto me dice que conocer la salida o la entrada no ayuda mucho para conocer la otra variable, lo cual es consistente con el hecho de que el canal tiene ruido y no es determinante.

Equivocación: es la incertidumbre que queda sobre la entrada al conocer la salida.
- La equivocación vale 0.7158 bits y la entropía a-priori (información mutua + equivocación) vale 0.9972 bits, es decir, que al conocer la salida, todavía quedan 0.7158 bits, que es aproximadamente el 72% de la incertidumbre, sobre cuál fue la entrada.

Perdida: es la incertidumbre que queda sobre la salida al conocer la entrada.
- La pérdida vale 1.4686 bits y la entropía de la salida (información mutua + pérdida) vale 1.75 bits, es decir, que al conocer la entrada, todavía quedan 1.4686 bits, que es aproximadamente el 84% de la incertidumbre, sobre cuál fue la salida.

Todo esto me dice que el canal no es bueno.

--------------------------- Inciso d) -------------------------
Análisis de la reducción de la matriz del canal:
- La matriz paso de tener 4 a 2 columnas, lo que me dice que habían dos columnas que eran combinación lineal de otras.
- La finalidad de esta reducción es simplificar el canal sin perder información relevante, ya que las columnas reducidas no aportaban información nueva al ser combinación lineal de otras.

--------------------------- Inciso e) -------------------------
Análisis de la capacidad del canal y la probabilidad de error:

Capacidad del canal: es la máxima cantidad de información que se puede transmitir a través del canal de forma efectiva.
- La capacidad del canal es de 0.2988 bits, lo que me dice que esta bastante limitado.
- El ideal sería que estuviera lo más cerca de 1 bit posible.
- Los valores de probabilidades a-priori que maximizan la capacidad son 0.6030 y 0.3970.

Probabilidad de error: es la probabilidad de que al transmitir un símbolo a través del canal, se reciba un símbolo diferente.
- La probabilidad de error es de 0.2812, lo que me dice que es bastante alta, ya que hay una probabilidad de que casi 1 de cada 3 símbolos recibidos sean diferentes al símbolo transmitido.

--------------------------- Inciso f) -------------------------
Análisis de la decodificación del mensaje:
- El mensaje se pudo decodificar debido a que solamente tuvo un error, el cual se pudo corregir gracias a las paridades.
'''
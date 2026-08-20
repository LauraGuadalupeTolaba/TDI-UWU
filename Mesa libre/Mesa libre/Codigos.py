import math
import random
from math import log2

CRITERIO_PAR = 'par'
CRITERIO_IMPAR = 'impar'

'''
Alfabeto fuente = {a, b, c, d, e}
Alfabeto codigo = {0, 1, 2}
palabras codigo = {0, 01, 10, 120, 2}
Codificacion es la accion de asignar palabras codigo a simbolos del alfabeto fuente
'''

# -------------------------------------------------- Unidad 2 --------------------------------------------------

# --------------------------------------------------- listas ---------------------------------------------------

def f_alfabeto(lista_cod):
    return sorted(list(set("".join(lista_cod))))

'''
Calcula la cantidad de información (en bits) asociada a cada probabilidad de la lista.

Procedimiento:
- Recorro la lista de probabilidades.
- Para cada probabilidad p>0 calculo log2(1/p), que es la información aportada por ese símbolo.
- Devuelvo una lista con esos valores (uno por cada probabilidad positiva).

Nota: se omiten probabilidades iguales a 0 para evitar logaritmos indefinidos.
'''
def funcion_lista_inf(lista):
    return [math.log2(1/p) for p in lista if p > 0]

'''
Calcula la entropía de una fuente sin memoria a partir de una lista de probabilidades.

Procedimiento:
- Calculo la información de cada símbolo usando log2(1/p) y las multiplico por la probabilidad correspondiente.
- Finalmente sumo todos esos términos para obtener la entropía H = Σ p log2(1/p).

Devuelve un número (en bits) que mide la incertidumbre promedio de la fuente.
'''
def entropia(lista):
    return sum((p * log2(1/p)) for p in lista if p>0)

'''
Entropía de una fuente binaria con probabilidades w y 1-w.

Procedimiento:
- Construyo la lista de probabilidades [w, 1-w].
- Llamo a `entropia` para calcular H = w log2(1/w) + (1-w) log2(1/(1-w)).

Devuelve la entropía en bits de la fuente binaria.
'''
def entropia_binaria(w):
    return entropia([w, 1-w])

'''
Obtiene el alfabeto de una cadena y la distribución de probabilidades
asociada a cada símbolo según su frecuencia.

Procedimiento:
- Identifico todos los símbolos distintos que aparecen en la cadena y los ordeno obteniendo el alfabeto fuente.
- Recorro el texto y acumulo la frecuencia de aparición de cada símbolo.
- Transformo las frecuencias en probabilidades dividiendolas por la longitud total del texto.
- Devuelvo el alfabeto ordenado junto con la lista de probabilidades correspondientes en el mismo orden.
'''
def alfabeto_y_probabilidades(texto):
    lista_alfabeto = list(set(texto))
    lista_alfabeto.sort()
    lista_cant = [0] * len(lista_alfabeto)

    for simbolo in texto:
        lista_cant[lista_alfabeto.index(simbolo)] += 1 # index devuelde el indice donde se encuentra un elemento de una lista
            
    total = sum(lista_cant)
    lista_p = [cant/total for cant in lista_cant]
    return lista_alfabeto, lista_p

'''
Genera una cadena aleatoria muestreando símbolos según una distribución dada.

Procedimiento:
- `lista_a` contiene los símbolos del alfabeto y `lista_p` sus probabilidades (mismas posiciones).
- Uso `random.choices` con `weights=lista_p` para seleccionar `longitud` símbolos ponderados.
- Uno a uno los concateno y devuelvo la cadena resultante.

Útil para simular mensajes de la fuente dada.
'''
def generar_texto_aleatorio_lista(lista_a, lista_p, longitud=100):
    return ''.join(random.choices(lista_a, weights=lista_p, k=longitud)) 

'''
Genera una cadena aleatoria seleccionando símbolos uniformemente de `lista_cod`.

Procedimiento:
- No se usan probabilidades; cada símbolo tiene la misma probabilidad implícita.
- Se eligen `longitud` símbolos con `random.choices` y se concatenan.

Devuelve la cadena generada.
'''
def cadena_aleatoria_sin_probabilidades(lista_cod, longitud=100):
    return "".join(random.choices(lista_cod, k=longitud))

'''
Crea palabras de longitud n combinando símbolos del alfabeto.

Procedimiento:
Procedimiento:
- Si n=1 (n = orden de la extensión), devuelvo el alfabeto original.
- Si n>1, recursivamente creo palabras de longitud n concatenando cada palabra de la extensión anterior con cada símbolo del alfabeto.
- Por ejemplo, con alfabeto {a,b} y n=2 obtengo {aa, ab, ba, bb}.
- Las probabilidades de las palabras se calculan multiplicando las probabilidades de cada símbolo de la palabra.
'''
def extension(alfabeto, lista_p, n):
    if n>1:
        alfabeto_aux, lista_aux = extension(alfabeto, lista_p, n-1)
        res_alf = [a + b for a in alfabeto_aux for b in alfabeto]
        res_p = [a * b for a in lista_aux for b in lista_p]
        return res_alf, res_p
    else:
        return alfabeto, lista_p

def muestra_lista_con_n_decimales(lista, n):
    elementos = [f"{x:.{n}f}" for x in lista]
    print("[" + ", ".join(elementos) + "]")

# --------------------------------------------------- matriz ---------------------------------------------------

# Fuentes de Markov ergodicas: todos son alcanzables
'''
Calcula el vector estacionario (distribución límite) de una cadena de Markov por iteración.

Procedimiento:
- Inicializo el vector con distribución uniforme [1/n,...].
- Itero: calculo el nuevo vector multimplicando la matriz de transición por el vector anterior.
- Comparo el vector actual con el anterior elemento a elemento y si alguna diferencia supera la tolerancia, calculo un nuevo vector y vuelvo a comparar hasta que la diferencia máxima sea menor que la tolerancia.
- Cuando la diferencia máxima es menor que la tolerancia considero que convergió y devuelvo el vector estacionario.

Devuelve una lista con la distribución estacionaria aproximada.
'''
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

'''
Calcula la entropía por símbolo de una fuente de Markov dada su matriz de transición.

Procedimiento:
- Obtengo el vector estacionario con el procedimiento que explico en el inciso f).
- Para cada estado i calculo la entropía condicional asociada a las probabilidades de transición desde i: Σ p_{j|i} log2(1/p_{j|i}).
- Multiplico cada entropía condicional por la probabilidad estacionaria del estado i y sumo todo.

Devuelve la entropía promedio por símbolo de la fuente Markoviana.
'''
# La use durante la cursada
def entropia_matriz(mat, tol):
    vec_est = vector_estacionario(mat, tol)
    return sum(vec_est[i] * sum(p * log2(1 / p) for p in [fila[i] for fila in mat] if p > 0) for i in range(len(mat)))

# No se porqué de la nada la tuve que usar en la mesa libre
def entropia_matriz(mat, tol):
    vec_est = vector_estacionario(mat, tol)
    mat = list(zip(*mat))
    return sum(vec_est[i] * sum(p * log2(1 / p) for p in [fila[i] for fila in mat] if p > 0) for i in range(len(mat)))

'''
Analiza una cadena de texto para extraer el alfabeto y construir la matriz de transición.

Procedimiento:
- Extraigo los símbolos únicos de la cadena y los ordeno.
- Recorro la cadena analizando pares consecutivos de símbolos (símbolo anterior → símbolo siguiente).
- Cuento cuántas veces aparece cada transición (por ejemplo, cuántas veces aparece 'a' seguida de 'b').
- Divido cada conteo por la cantidad de veces que aparece el símbolo anterior para obtener probabilidades.
- Devuelvo el alfabeto y la matriz de transición armada con las probabilidades obtenidas.
'''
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

def muestra_mat_con_n_decimales(mat, n):
    for i in range(len(mat)):
        for j in range(len(mat[0])):
            print(f'{mat[i][j]:.{n}f}', end=" ")
        print()

'''
Genera texto siguiendo una cadena de Markov definida por `mat`.

Procedimiento:
- Elijo el primer símbolo uniformemente entre el alfabeto.
- Traspondo `mat` para trabajar con columnas (probabilidades condicionadas al símbolo actual).
- Para cada paso selecciono el siguiente símbolo usando las probabilidades de la columna correspondiente al símbolo actual.
- Concateno los símbolos y devuelvo la cadena completa.

Nota: la elección inicial es uniforme; esto puede cambiar si se desea usar una distribución inicial distinta.
'''
def generar_texto_aleatorio_matriz(alfabeto, mat, longitud=100):
    texto = []
    n = len(alfabeto)
    texto.append(random.choices(alfabeto, weights=[1 / n for _ in alfabeto])[0]) # k=1 por defecto. Y [0] es para quedarme con el elemento de la lista, no con la lista

    mat = list(zip(*mat)) # Traspone la matriz, es decir, cambia filas por columnas
    for _ in range(longitud-1):
        texto.append(random.choices(alfabeto, weights=mat[alfabeto.index(texto[-1])])[0]) # mat[alfabeto.index(texto[-1]) es la columna de la ultima letra

    return "".join(texto)

'''
Verifica si una fuente tiene memoria mediante la matriz de transición.

Datos a tener en cuenta:
- Una fuente sin memoria tiene transiciones uniformes (todos los valores iguales en cada columna).
- Una fuente con memoria tiene transiciones distintas (los valores varian según el símbolo anterior).

Procedimiento:
- Recorro cada columna de la matriz y calculo la diferencia entre el máximo y mínimo valor.
- Si esa diferencia supera la tolerancia `tol`, la fuente tiene memoria.
'''
def verifica_fuente_con_memoria(mat, tol):
    con_memoria = False
    i = 0

    while i<len(mat) and not con_memoria:
        if max(mat[i]) - min(mat[i]) > tol:
            con_memoria = True
        else:
            i += 1

    return con_memoria


# -------------------------------------------------- Unidad 3 --------------------------------------------------

'''
if (es singular):
    es bloque
else:
    if (es instantaneo):
        es univocamente decodificable
    else:
        if (es univocamente decodificable):
            ...

Si se cumple la inecuación de Kraft, existe al menos un código instantaneo con esas longitudes.
Para verificar si este codigo es instantaneo hay que chequear los prefijos.

Como los códigos unívocos incluyen a los instantáneos, Mac Millan demuestra que la inecuación
de Kraft es condición necesaria y suficiente para la existencia de al menos un código unívoco.

Inecuación de Kraft: Σ 1/r^l <= 1
'''

'''
Comprueba si hay códigos repetidos en la lista.

Procedimiento:
- Un código singular tiene palabras código duplicadas (no son todas únicas).
- Cuento la cantidad de códigos diferentes.
- Si hay menos códigos diferentes que códigos totales, hay repetidos y por ende, es singular.
- Devuelvo True si hay repetidos, False si todos son únicos.
'''
def es_singular(lista_cod):
    return len(lista_cod) != len(set(lista_cod))

'''
Comprueba si los códigos son instantáneos (ninguno es prefijo de otro).

Procedimiento:
- Un código es instantáneo si puedes decodificar inmediatamente sin mirar símbolos futuros.
- Esto sucede cuando ningún código es el comienzo de otro código (prefijo).
- Por ejemplo, {0, 10, 11} es instantáneo, pero {0, 01} no lo es porque "0" es prefijo de "01".
- Primero verifico si es singular (si es singular, no es instantáneo)
- Si no es singular verifico para cada código si alguno de sus prefijos aparece en la lista.
- Devuelvo True si no hay prefijos y False si hay alguno.
'''
def es_instantaneo(lista_cod):
    if len(lista_cod) != len(set(lista_cod)): # si es singular => no es instantaneo
        return False
    else:
        for codigo in lista_cod:
            for i in range(1, len(codigo)):
                if codigo[:i] in lista_cod: # se fija si en lista_cod hay un elemento (prefijo) que este fomado por los primeros i caracteres de codigo
                    return False
        return True
    
'''
Verifica si un conjunto de códigos es unívocamente decodificable mediante el algoritmo de Sardinas-Patterson.

Procedimiento:
- Si el código es instantáneo entonces es unívocamente decodificable.
- Si no, inicializo un conjunto S como vacío y una lista con las palabras código.
- Iterativamente construyo ese conjunto S comparando cada código de la lista actual con la original y agregando en el conjunto S los sufijos de los códigos de la lista original que tienen como prefijo a algún código de la lista actual, por ejemplo, si el código actual es "01" y hay un código original "011", entonces se agrega el sufijo "1".
- Si en alguna iteración el conjunto S es vacío o ya había aparecido antes, el código es unívocamente decodificable.
- Si en el conjunto S aparece alguna palabra que también está en la lista original de códigos, el código no es unívocamente decodificable.

El procedimiento termina cuando se detecta una condición de parada del algoritmo de Sardinas-Patterson.
'''
def es_univocamente_decodificable(lista_cod):
    if es_instantaneo(lista_cod):
        return True
    else:
        s = set()
        lista_aux = lista_cod
        lista_ss = []
        
        while True:
            for cod in lista_cod:
                for cod_s in lista_aux:
                    if cod!=cod_s and cod.startswith(cod_s):
                        s.add(cod[len(cod_s):])
            
            if s in lista_ss or not s: # S repetido o S = Ø
                return True
            
            for cod in s:
                if cod in lista_cod:
                    return False

            lista_ss.append(frozenset(s))
            lista_aux = list(s)
            s.clear()

def es_univocamente_decodificable_con_pasos(lista_cod):
    if es_instantaneo(lista_cod):
        return True
    else:
        print("Paso a paso de Sardinas-Patterson:")
        paso = 1
        s = set()
        lista_aux = lista_cod
        lista_ss = []
        
        while True:
            for cod in lista_cod:
                for cod_s in lista_aux:
                    if cod!=cod_s and cod.startswith(cod_s):
                        s.add(cod[len(cod_s):])
            
            print("Paso {0}: {1}".format(paso, list(s)))
            paso += 1

            if s in lista_ss or not s: # S repetido o S = Ø
                return True
            
            for cod in s:
                if cod in lista_cod:
                    return False

            lista_ss.append(frozenset(s))
            lista_aux = list(s)
            s.clear()

'''
Devuelve las longitudes (cantidad de símbolos) de cada palabra código en la lista.
'''
def f_longitudes(lista_cod):
    return [len(cod) for cod in lista_cod]

'''
Calcula la suma de Kraft Σ 1/r^l para las longitudes del código.

Procedimiento:
- Obtengo las longitudes de cada palabra.
- Calculo r como el tamaño del alfabeto del código (número de símbolos distintos usados en las palabras).
- Calculo la sumatoria de Kraft como la sumatoria de 1/r^l, donde l es la longitud de cada palabra.
'''
def sumatoria_kraft(lista_cod):
    lista_long = f_longitudes(lista_cod)
    r = len(set("".join(lista_cod))) # "".join para hacer la cadena de todos los caracteres de la lista de codigos y set para sacar los repetidos
    return sum(1/r**l for l in lista_long)

'''
Calcula la cantidad entera mínima de símbolos en base r necesarios para representar cada probabilidad.

Procedimiento:
- Para cada probabilidad p>0 calculo log_r(1/p) = log(1/p)/log(r).
- Aplico `ceil` para obtener un número entero de símbolos que garantice cubrir la información (redondeo hacia arriba).
- Devuelvo la lista de esos valores enteros.
'''
def funcion_lista_inf_baseR(lista, r):
    return [math.log(1/p, r) for p in lista if p > 0]

'''
Calcula una estimación de la entropía en unidades de símbolos de base r usando información entera.

Procedimiento:
- Calculo r como el tamaño del alfabeto del código.
- Calculo la información de cada símbolo usando log2(1/p) y las multiplico por la probabilidad correspondiente.
- Finalmente sumo todos esos términos para obtener la entropía H = Σ p log2(1/p).
'''
def entropia_baseR(lista_cod, lista_p):
    r = len(set("".join(lista_cod)))
    return sum((p * math.log(1/p, r)) for p in lista_p if p > 0)

'''
Calcula la longitud media del código dada la distribución de probabilidades.

Procedimiento:
- Obtengo las longitudes de cada palabra.
- Multiplico cada longitud por la probabilidad correspondiente y sumo todo.
- Devuelvo la longitud media esperada por símbolo.
'''
def longitud_media(lista_cod, lista_p):
    lista_long = f_longitudes(lista_cod)
    return sum(p*l for p,l in zip(lista_p, lista_long))

'''
Comprueba si un código es compacto.

Procedimiento:
- Verifico que el código sea instantáneo, si no lo es, no puedo ser compacto.
- Si es instantaneo, calculo r como el tamaño del alfabeto del código.
- Para cada palabra código comparo su longitud con la información que aporta redondeada hacia arriba (techo de log(1/p) en base r).
- Si para todas las palabras código la longitud es menor o igual a la información redondeada hacia arriba, el código es compacto, si no es falso.
'''
def es_compacto(lista_cod, lista_p):
    if es_instantaneo(lista_cod):
        r = len(set("".join(lista_cod)))
        for cod, p in zip(lista_cod, lista_p):
            if len(cod) > math.ceil(math.log(1/p, r)):
                return False
        return True
    else:
        return False
    

# -------------------------------------------------- Unidad 4 --------------------------------------------------

'''
Genera las probabilidades del alfabeto extendido de orden n a partir
de las probabilidades de orden 1.

Procedimiento:
- Si el orden es 1, devuelvo las probabilidades originales.
- Para órdenes mayores, obtengo recursivamente las probabilidades
    del orden anterior y luego construyo todas las combinaciones posibles
    multiplicando cada probabilidad del orden anterior por cada probabilidad base.
- El resultado es la lista de probabilidades para palabras de longitud n.
'''
def probabilidades_extension(lista_p, n):
    if n>1:
        lista_aux = probabilidades_extension(lista_p, n-1)
        res_p = [a * b for a in lista_aux for b in lista_p]
        return res_p
    else:
        return lista_p

'''
Verifica las desigualdades de Shannon-Fano para un orden de extensión n.

Procedimiento:
- Calculo las probabilidades del alfabeto extendido de orden n.
- Calculo la entropía en la base apropiada y la longitud media
    de las palabras extendidas.
- Compruebo si se cumple h <= L/n < h + 1/n, que es la condición de
    acotamiento utilizada en el teorema de codificación de fuentes.
'''
def verifica_shannon_fano(lista_cod, lista_p, n):
    lista_p_extension = probabilidades_extension(lista_p, n)
    h = entropia_baseR(lista_cod, lista_p)
    l = longitud_media(lista_cod, lista_p_extension)
    return h <= l/n and l/n < h + 1/n

'''
Calcula el rendimiento del código respecto a la entropía para un
orden de extensión dado.

Procedimiento:
- Obtengo la entropía de la fuente en la base adecuada.
- Calculo la longitud media para el orden de extensión indicado.
- Devuelvo la división entre la entropía y la longitud media.
'''
def f_rendimiento(lista_cod, lista_p, orden_extension=1):
    return orden_extension * entropia_baseR(lista_cod, lista_p) / longitud_media(lista_cod, probabilidades_extension(lista_p, orden_extension))

'''
Calcula la redundancia del código como complemento del rendimiento.

Procedimiento:
- Obtengo el rendimiento para el orden de extensión deseado.
- La redundancia es 1 menos ese rendimiento.
'''
def f_redundancia(lista_cod, lista_p, orden_extension=1):
    return 1 - orden_extension * entropia_baseR(lista_cod, lista_p) / longitud_media(lista_cod, probabilidades_extension(lista_p, orden_extension))

'''
Construye un código de Huffman a partir de una lista de probabilidades.

Procedimiento:
- Se parte de un conjunto de nodos individuales, cada uno asociado a una probabilidad y a los símbolos que representa.
- Se ordenan los nodos de mayor a menor probabilidad.
- En cada paso se seleccionan los dos nodos de menor probabilidad y se unen en un nodo padre cuya probabilidad es la suma de ambas.
- A los símbolos del primer nodo se les antepone un bit (en este caso 0) y a los del segundo otro bit (en este caso 1).
- Se repite la fusión hasta que todos los símbolos forman parte de un único nodo, momento en el cual cada símbolo tiene asociada su palabra código.
- El resultado es el código de Huffman correspondiente, con longitudes de palabra acordes a las probabilidades, es decir, palabras más cortas para los símbolos más probables.
'''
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

'''
Genera un código según el método de Shannon-Fano a partir de probabilidades.

Procedimiento:
- Se ordenan los símbolos de mayor a menor probabilidad y se busca un punto de partición en el que las probabilidades acumuladas de cada lado sean lo más parecidas posible.
- El conjunto se divide en dos sub-conjuntos, cada uno de los cuales se trata de forma independiente aplicando la misma estrategia de partición recursiva.
- A las palabras generadas para el primer sub-conjunto se les antepone un bit (en este caso 1) y a las del segundo otro bit (en este caso 0), garantizando que ningún código es prefijo de otro.
- La recursividad termina cuando queda un solo símbolo, al que se le asigna la cadena vacía, y a la vuelta de la recursividad se van construyendo las palabras código correspondientes a cada símbolo.
'''
def shannon_fano(lista_p):
    if len(lista_p) > 1:
        lista_cod = ["" for _ in lista_p]
        aux = [[p, i] for i, p in enumerate(lista_p)]
        aux.sort(reverse=True)
        lista_p_aux = lista_p.copy() # para no asignar la referencia
        lista_p_aux.sort(reverse=True)
        acum = aux[0][0]
        total = sum(lista_p)
        long_lista_p = len(lista_p)
        pos = 1

        while pos < long_lista_p and abs(total/2 - acum) > abs(total/2 - acum - aux[pos][0]):
            acum += aux[pos][0]
            pos += 1

        lista_cod_1 = shannon_fano(lista_p_aux[:pos])
        lista_cod_0 = shannon_fano(lista_p_aux[pos:])

        for i in range(pos):
            lista_cod[aux[i][1]] = "1" + lista_cod_1[i]

        for i in range(pos, long_lista_p):
            lista_cod[aux[i][1]] = "0" + lista_cod_0[i-pos]

        return lista_cod
    else:
        return [""]

'''
Transforma un mensaje de texto en una secuencia de bytes aplicando un código
binario prefijado y añade información de relleno para alinear a bytes.

Procedimiento:
- Sustituyo cada carácter por la palabra código que le corresponde según el código, concatenando todas las palabras en un único mensaje.
- Para poder guardar todo en bytes es necesario que la longitud total sea múltiplo de ocho; entonces calculo cuántos ceros de relleno se requieren y los añado al final.
- Los tres primeros bits del mensaje final se reservan para codificar el número de ceros de relleno añadidos, lo que permite recuperarlos en la decodificación.
- Finalmente, divido el mensaje en bloques de ocho bits y convierto cada uno a un entero para formar el `bytearray` devuelto.
'''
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

'''
Decodifica un `bytearray` producido por el método de codificación anterior
y reconstruye el mensaje textual.

Procedimiento:
- Convierto cada byte a su representación de 8 bits y uno los bloques.
- Extraigo los primeros 3 bits para conocer cuántos ceros de padding se añadieron en el codificado y recorto esos bits del mensaje codificado.
- Recorro el mensaje codificado buscando prefijos que coincidan con palabras del código. Cada vez que encuentro una palabra, la traduzco al símbolo correspondiente y avanzo en el mensaje codificado.
- Devuelvo la cadena reconstruida.
'''
def decodificar(mensaje_bytearray, alfabeto, lista_cod):
	mensaje_codificado = "".join(format(byte, "08b") for byte in mensaje_bytearray) # "0b8" es para que convierta a binario de 8 bits completando con 0's si faltan
	cant_ceros = mensaje_codificado[:3]
	mensaje_codificado = mensaje_codificado[3:]
	i = 0
	diccionario_alfabeto_codigos = dict(zip(lista_cod, alfabeto))
	mensaje_decodificado = ""
	long_mensaje = len(mensaje_codificado) - int(cant_ceros, 2)
	long_lista_cod = len(lista_cod)

	while i < long_mensaje:
		sigue = True
		j = 0
		while j in range(long_lista_cod) and sigue:
			if mensaje_codificado[i:].startswith(lista_cod[j]):
				mensaje_decodificado += diccionario_alfabeto_codigos[lista_cod[j]]
				i += len(lista_cod[j])
				sigue = False
			else:
				j += 1

	return mensaje_decodificado

'''
Calcula la tasa de compresión comparando el tamaño original en bits
con el tamaño efectivo del mensaje codificado.

Procedimiento:
- Calculo el tamaño original como 8 veces la longitud del texto, ya que cada caracter ocupa 8 bits.
- Reconstruyo el mensaje binario del `bytearray` y extraigo los 3 bits iniciales que indican la cantidad de ceros añadidos.
- Resto esos 3 bits de cabecera y la cantidad de ceros añadidos para obtener el tamaño comprimido real en bits.
- Devuelvo la división entre el tamaño original y comprimido.
'''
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

'''
Codifica una cadena mediante run-length encoding (RLC).

Procedimiento:
- Recorro la cadena contando repeticiones consecutivas de cada símbolo.
- Para cada seguidilla de símbolos iguales escribo la cantidad seguida del símbolo.
- Limito la cuenta a 255 para que entre en un solo byte.
- Devuelvo un `bytearray` con la secuencia codificada como pares (cantidad, símbolo).
'''
def codificar_RLC(mensaje):
    mensaje_codificado = ""
    pos = 1
    long_mensaje = len(mensaje)

    while pos < long_mensaje:
        cant = 1
        while pos < long_mensaje and mensaje[pos-1] == mensaje[pos] and cant < 255: # cuando cant llega a 255 se corta ya que el 256 ya no se puede representar en un byte por lo que no lo puedo meter completo en un bytearray
            cant += 1
            pos += 1
        
        mensaje_codificado += str(cant) + mensaje[pos-1]
        pos += 1

    return bytearray(mensaje_codificado, 'utf-8')

'''
Decodifica una secuencia codificada por RLC en el formato empleado
por la función anterior.

Procedimiento:
- Recorro el `bytearray` de dos en dos, interpretando el primer byte como la cantidad y el segundo como el símbolo.
- Repito el carácter la cantidad indicada y lo concateno a la salida.
- Devuelvo la cadena reconstruida.
'''
def decodificar_RLC(mensaje_bytearray):
    mensaje_decodificado = ""
    for pos in range(0, len(mensaje_bytearray), 2):
        mensaje_decodificado += chr(mensaje_bytearray[pos+1]) * int(chr(mensaje_bytearray[pos]))

    return mensaje_decodificado

'''
Calcula la distancia de Hamming de un código.

Procedimiento:
- Comparo cada par de palabras y cuento las posiciones distintas entre ellas.
- Me quedo con la mínima de esas distancias.
- A partir de esa distancia mínima obtengo cuántos errores pueden detectarse (distancia - 1) y cuántos pueden corregirse (distancia - 1) / 2).
- Devuelvo la distancia mínima, la cantidad de errores detectables y la cantidad de errores corregibles.
'''
def distancia_hamming(lista_cod):
    longitud = len(lista_cod)
    distancia_minima = float('inf') # float('inf') = infinito

    for i in range(longitud):
        for j in range(i + 1, longitud):
            distancia = sum(c1 != c2 for c1, c2 in zip(lista_cod[i], lista_cod[j])) # genero elementos booleanos comparando cada caracter y luego sum() transforma los True en 1's y los False en 0's y los suma
            if distancia < distancia_minima:
                distancia_minima = distancia

    cant_errores_detectables = distancia_minima - 1
    cant_errores_corregibles = int((distancia_minima - 1) / 2)

    return distancia_minima, cant_errores_detectables, cant_errores_corregibles

'''
Convierte un carácter a su representación binaria de 8 bits añadiendo un bit de paridad par.

Procedimiento:
- Obtengo la representación numérica del carácter con el código ASCII.
- Calculo la paridad par (si la cantidad de bits iguales a 1 es par, el bit de paridad es 0, y si es impar, el bit de paridad es 1).
- Desplazo el byte a la izquierda para reservar un bit y pongo el bit de paridad como el menos significativo.
- Devuelvo la representación binaria del resultado.
'''
def char_a_byte_con_paridad_par(car):
        byte = ord(car)
        paridad = byte.bit_count() % 2
        return bin(byte << 1 | paridad)

'''
Convierte un carácter a su representación binaria de 8 bits añadiendo un bit de paridad impar.

Procedimiento:
- Obtengo la representación numérica del carácter con el código ASCII.
- Calculo la paridad par (si la cantidad de bits iguales a 1 es impar, el bit de paridad es 0, y si es par, el bit de paridad es 1).
- Desplazo el byte a la izquierda para reservar un bit y pongo el bit de paridad como el menos significativo.
- Devuelvo la representación binaria del resultado.
'''
def char_a_byte_con_paridad_impar(car):
    byte = ord(car)
    paridad = int(byte.bit_count() % 2 == 0)
    return bin(byte << 1 | paridad)

'''
Verifica si un byte codificado con un bit de paridad par es consistente.

Procedimiento:
- Interpreto la cadena binaria como entero.
- Extraigo el bit de paridad y el resto de los 7 bits de dato.
- Calculo la paridad de los bits de dato y la comparo con el bit de paridad extraido; si son iguales, el byte es consistente.
'''
def verifica_byte_paridad_par(byte):
        byte = int(byte, 2)
        paridad = byte & 0x1
        byte = byte >> 1 & 0x7F
        return byte.bit_count() % 2 == paridad

'''
Verifica si un byte codificado con un bit de paridad impar es consistente.

Procedimiento:
- Interpreto la cadena binaria como entero.
- Extraigo el bit de paridad y el resto de los 7 bits de dato.
- Calculo la paridad de los bits de dato y la comparo con el bit de paridad extraido; si son iguales, el byte es consistente.
'''
def verifica_byte_paridad_impar(byte):
        byte = int(byte, 2)
        paridad = byte & 0x1
        byte = byte >> 1 & 0x7F
        return byte.bit_count() % 2 != paridad

'''
Construye una matriz de bytes con paridad horizontal, vertical y cruzada (paridad par) a partir de una cadena de caracteres.

Procedimiento:
- Para cada carácter calculo su byte con un bit de paridad par.
- Construyo una matriz en la que cada fila es ese byte representado como lista de bits y voy sumando los bits por columna (excepto la última columna de cada fila que es la de paridad).
- A partir de las sumas de columnas obtengo la cantidad de 1's y con eso, obtengo los bits de paridad horizontal (uno por columna) y el bit de paridad cruzada.
- Inserto la fila de paridades horizontales como primera fila y convierto cada fila a su entero byte correspondiente.
- Devuelvo el `bytearray` resultante.
'''
def cadena_a_bytearray_paridad_par(cadena):
    mat = []
    cant_1s_horizontal = [0] * 8
    paridad_horizontal = []

    for car in cadena:
        car = ord(car)
        paridad = car.bit_count() % 2
        byte = car << 1 | paridad
        byte = format(byte, '08b') # format(byte, '08b') devuelve un string que representa 8 bits rellenando con cero
        mat.append(list(byte))

        for i, bit in enumerate(byte[:-1]):
            cant_1s_horizontal[i] += int(bit)

    paridad_horizontal = [cant % 2 for cant in cant_1s_horizontal[:-1]]
    paridad_horizontal.append(sum(paridad_horizontal) % 2)

    mat.insert(0, paridad_horizontal)
    mat = ["".join(map(str, fila)) for fila in mat] # map aplica una funcion (en este caso str()) a cada elemento de un iterable (en este caso la fila), es decir, hace string a todos los elementos de la fila y luego el join los une, quedandome una lista de strings
    return bytearray(int(fila, 2) for fila in mat)

'''
Recupera la cadena original desde un `bytearray` protegido con paridad
horizontal y vertical (paridad par) e intenta corregir errores simples.

Procedimiento:
- Convierto cada byte a su representación de 8 bits y construyo una matriz de bits.
- Rocorro la matriz calculando la cantidad de 1's por fila y columna y con esta información luego obtengo las paridades horizontales y verticales.
- Comparo las paridades obtenidas con las almacenadas en la matriz para detectar discrepancias.
- Si se detecta un único error por fila y por columna lo corrijo invirtiendo el bit en la intersección.
- Si se corrigio, convierto los bytes de datos a caracteres, y si hay más de un error devuelvo la cadena vacía.
'''
def bytearray_paridad_par_a_cadena(mat):
    mat = [list(format(byte, '08b')) for byte in mat]
    filas = len(mat)
    paridad_vertical = [0] * (filas - 1)
    paridad_horizontal = [0] * 7

    for i in range(1, filas):
        for j in range(7):
            paridad_vertical[i-1] += int(mat[i][j])
            paridad_horizontal[j] += int(mat[i][j])
        paridad_vertical[i-1] %= 2

    paridad_horizontal = [cant % 2 for cant in paridad_horizontal]

    errores_horizontal = []
    errores_vertical = []
    cont_errores_horizontal = 0
    cont_errores_vertical = 0
    i = 0
    while i < 7 and cont_errores_horizontal < 2 and cont_errores_vertical < 2:
        errores_horizontal.append(int(paridad_horizontal[i] != int(mat[0][i])))
        cont_errores_horizontal += int(paridad_horizontal[i] != int(mat[0][i]))
        i += 1

    if cont_errores_horizontal < 2:
        i = 0
        while i < filas-1 and cont_errores_vertical < 2:
            errores_vertical.append(int(paridad_vertical[i] != int(mat[i+1][-1])))
            cont_errores_vertical += int(paridad_vertical[i] != int(mat[i+1][-1]))
            i += 1

        if cont_errores_horizontal == 1 and cont_errores_vertical == 1:
            mat[errores_vertical.index(True)][errores_horizontal.index(True)] = int(mat[errores_vertical.index(True)][errores_horizontal.index(True)] == '0')
        cadena = ""
        for i in range(1, filas):
            cadena += chr(int("".join(mat[i][:-1]), 2))
        return cadena
    else:
        return ""
    

# -------------------------------------------------- Unidad 5 --------------------------------------------------

'''
Construye la matriz de probabilidades de un canal a partir de dos secuencias emparejadas.

Procedimiento:
- Determina los alfabetos ordenados de entrada y salida.
- Inicializa una matriz de ceros con filas para cada símbolo de entrada y columnas para cada símbolo de salida.
- Recorre ambas secuencias de forma paralela y va sumando recuentos en la celda correspondiente (en la matriz) a cada par observado y cuenta la cantidad de ocurrencias por símbolo de entrada.
- Normaliza cada fila dividiéndola por la cantidad de ocurrencias de su símbolo de entrada correspondiente para obtener las probabilidades condicionales.
- Devuelva la matriz resultante, que representa P(salida/entrada).
'''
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

'''
Calcula las probabilidades a-priori de los símbolos en un texto.

Procedimiento:
- Extrae y ordena el alfabeto de entrada.
- Recorre el texto contando cuántas veces aparece cada símbolo y contando la cantidad total de caracteres.
- Divide cada frecuencia por la longitud total de la cadena.
- Devuelve la lista de probabilidades en el mismo orden que el alfabeto.
'''
def p_priori(entrada):
    alfabeto = sorted(set(entrada))
    lista_priori = [0 for _ in range(len(alfabeto))]
    total = 0
    
    for car in entrada:
        lista_priori[alfabeto.index(car)] += 1
        total += 1

    return [cant/total for cant in lista_priori]

'''
Calcula la distribución de probabilidades de los símbolos que salen de un canal.

Procedimiento:
- Partiendo de la matriz del canal y las probabilidades a-priori.
- Para cada columna (salida), calculo la sumatoria de todas las probabilidades condicionales (de esa columna) por sus probabilidades a-priori correspondientes.
- Retorna las probabilidades de salida.
'''
def p_salida(lista_priori, mat):
    cant_filas = len(mat)
    cant_col = len(mat[0])
    lista_p_salida = [0] * cant_col
    for i in range(cant_filas):
        for j in range(cant_col):
            lista_p_salida[j] += lista_priori[i] * mat[i][j]
    return lista_p_salida

'''
Invierte la matriz de canal usando la regla de Bayes para obtener probabilidades a-posteriori.

Procedimiento:
- Calcula las probabilidades de salida de cada símbolo.
- Para cada combinación de entrada y salida aplica P(entrada/salida) = P(salida/entrada) * P(entrada) / P(salida), evitando divisiones por cero y guardandolas en una nueva matriz.
- Devuelve la matriz.
'''
def p_posteriori(lista_priori, mat):
    cant_filas = len(mat)
    cant_col = len(mat[0])
    lista_p_salida = p_salida(lista_priori, mat)
    mat_posteriori = [[0 for _ in mat[0]] for _ in mat]

    for i in range(cant_filas):
        for j in range(cant_col):
            mat_posteriori[i][j] = mat[i][j] * lista_priori[i] / lista_p_salida[j] if lista_p_salida[j] > 0 else 0

    return mat_posteriori

'''
Construye la matriz de probabilidades conjuntas de entrada y salida.

Procedimiento:
- Para cada elemento de la matriz multiplica la probabilidad a-priori por la probabilidad condicional P(salida/entrada) y la guarda en una nueva matriz que resulta ser la de probabilidades simultaneas.
'''
def p_simultaneas(lista_priori, mat):
    cant_filas = len(mat)
    cant_col = len(mat[0])
    mat_simultanea = [[0 for _ in mat[0]] for _ in mat]

    for i in range(cant_filas):
        for j in range(cant_col):
            mat_simultanea[i][j] = mat[i][j] * lista_priori[i]

    return mat_simultanea

'''
Calcula la entropía de la fuente usando sus probabilidades a-priori.

Procedimiento:
- Para cada probabilidad distinta de cero calcula p * log2(1/p) y luego se suman todos esos términos para obtener la entropía a-priori.
'''
def entropia_priori(lista_priori):
    return sum((p * math.log2(1/p) if p > 0 else 0) for p in lista_priori)

'''
Calcula la entropía condicionada asociada a cada posible salida del canal.

Procedimiento:
- Obtiene la matriz de probabilidades a-posteriori.
- Para cada salida calcula la entropía usando las probabilidades a-posteriori obtenidas.
- Devuelve una lista con estas probabilidades.
'''
def entropia_posteriori(lista_priori, mat):
    cant_filas = len(mat)
    cant_col = len(mat[0])
    mat_posteriori = p_posteriori(lista_priori, mat)
    lista_entropia_posteriori = [0] * cant_col

    for i in range(cant_filas):
        for j in range(cant_col):
            lista_entropia_posteriori[j] += mat_posteriori[i][j] * math.log2(1/mat_posteriori[i][j]) if mat_posteriori[i][j] > 0 else 0

    return lista_entropia_posteriori

'''
Equivocacion = H(A/B) = entropia media a-posteriori

Procedimiento:
- Obtiene las probabilidades de salida y las entropías a-posteriori por cada salida.
- Multiplica cada entropía por la probabilidad de su salida y suma todo.
- El resultado es la equivocación.
'''
def equivocacion(lista_priori, mat):
    lista_p_salida = p_salida(lista_priori, mat)
    lista_entropia_posteriori = entropia_posteriori(lista_priori, mat)
    return sum(p * h for p, h in zip(lista_p_salida, lista_entropia_posteriori))

'''
Perdida = H(B/A)

Procedimiento:
- Para cada entrada de la matriz del canal calcula las entropías.
- Multiplica cada valor por la probabilidad a-priori correspondiente.
- Suma todos los productos para obtener la perdida H(B/A).
'''
def perdida(lista_priori, mat):
    lista_entropia = [sum(p * math.log2(1/p) if p > 0 else 0 for p in fila) for fila in mat]
    return sum(p * h for p, h in zip(lista_priori, lista_entropia))

'''
Calcula la entropía del suceso simultaneo H(A,B).

Procedimiento:
- Construye la matriz de probabilidades simultaneas.
- Para cada celda con probabilidad positiva calcula p * log2(1/p) y suma todo.
- Devuelve la suma total.
'''
def entropia_afin(lista_priori, mat):
    cant_filas = len(mat)
    cant_col = len(mat[0])
    mat_simultanea = p_simultaneas(lista_priori, mat)
    entropia = 0

    for i in range(cant_filas):
        for j in range(cant_col):
            entropia += mat_simultanea[i][j] * math.log2(1/mat_simultanea[i][j]) if mat_simultanea[i][j] > 0 else 0

    return entropia

'''
Calcula la información mutua entre la entrada y la salida del canal.

Procedimiento:
- Obtengo la entropia a-priori y la equivocacion y las resto.

Analisis:
Es la cantidad de información que se obtiene de la entrada gracias al conocimiento de la salida.
'''
def informacion_mutua(lista_priori, mat):
    return entropia_priori(lista_priori) - equivocacion(lista_priori, mat)

# -------------------------------------------------- Unidad 6 --------------------------------------------------

'''
Determina si el canal es sin ruido.

Procedimiento:
- Para cada columna cuenta las probabilidades positivas.
- Si llega a dos en alguna columna tiene ruido, de lo contrario no tiene.
'''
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

'''
Comprueba si el canal es determinante, es decir, si cada entrada del canal se asocia a lo sumo una salida.

Procedimiento:
- Para cada fila cuenta las probabilidades positivas.
- Si llega a dos en alguna fila retorna False, de lo contrario True.
'''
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

'''
Procedimiento:
- Realizo una multiplicacion matricial entre las dos matrices en serie.
'''
def matriz_serie(mat1, mat2):
    mat = [[0 for _ in mat2[0]] for _ in mat1]
    cant_filas = len(mat)
    cant_col = len(mat[0])

    mat2 = list(zip(*mat2))

    for i in range(cant_filas):
        for j in range(cant_col):
            mat[i][j] = sum(m1 * m2 for m1, m2 in zip(mat1[i], mat2[j]))

    return mat

'''
Comprueba si una columna es un múltiplo escalar de otra.

Procedimiento:
- Busca una fila donde la segunda columna sea mayor a cero para obtener una constante de proporción con la primer columna.
- Verifica que esa constante se repita en todas las filas de la columna, es decir, si cada elemento de la columna c1 es igual al elemento correspondiente de la columna c2 multiplicado por la constante.
- Devuelve True (son reducibles) si existe proporcionalidad entre las columnas y False en caso contrario.
'''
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

'''
Genera la matriz de transformación necesaria para eliminar una columna mediante otra en una reducción lineal.

Procedimiento:
- Construye una matriz determinante de modo que al multiplicar por la matriz original se suman las dos columnas.
'''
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

'''
Reduce una matriz eliminando columnas linealmente dependientes.

Procedimiento:
- Pruebo combinaciones de columnas hasta encontrar una posible reducción (dos columnas que son combinación lineal entre ellas), luego obtengo su matriz determinante y hago una multiplicación matricial entre la matriz original y la determinante, obteniendo la matriz reducida. Este proceso se repite hasta cubrir todas las combinaciones de columnas posibles (de esta forma se hacen todas las reducciones posibles).
'''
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

'''
Determina si todas las filas de una matriz contienen los mismos elementos, es decir, si el canal es simétrico/uniforme.

Procedimiento:
- Busco filas con elementos distintos. Si encuentro aunque sea dos distintas, no es simétrica, y sino sí es simétrica.

Procedimiento más técnico:
- Comparo fila a fila (ordenadas) hasta encontrar una fila con contenido distinto. Si encuentro filas distintas, retorno False y sino True.
'''
def es_uniforme(mat):
    primer_fila = sorted(mat[0])
    for fila in mat:
        if sorted(fila) != primer_fila:
            return False
    return True

'''
Calcula la capacidad según el tipo de canal.

Procedimiento:
- Si la matriz es determinante, la capacidad es log2(número de salidas).
- Si no tiene ruido, usar el log2(número de entradas).
- Si es uniforme, calcula la capacidad como log2(número de salidas) menos la entropía de una fila (entrada).
- Retorna None si ninguna de las condiciones aplica.
'''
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

'''
Calcula la capacidad de un canal binario simétrico.

Procedimiento:
- Inicializar p (probabilidad) en 0 y avanzar en pasos de hasta 1 (a elección) hasta llegar a p=1.
- Para cada valor de p calcula la información mutua del canal buscando la máxima.
- Guarda la máxima información obtenida y el valor de p que la produce.
- Devuelve la capacidad (información mutua máxima) y la distribución de probabilidad correspondiente.
'''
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

'''
Estima la probabilidad de error mínima bajo una regla de decisión llamada máxima posibilidad condicional.

Procedimiento:
- Calcula las probabilidades de las salidas del canal.
- Para cada salida, obtiene las probabilidades a-posteriori de todas las entradas.
- La probabilidad de error condicional es 1 menos la mayor probabilidad a-posteriori de esa salida.
- Se multiplica cada una de esas probabilidades condicionales por la probabilidad de la salida correspondiente y se suma todo obteniendo la probabilidad global de error.
- Devuelve la probabilidad global de error.
'''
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

# --------------------------------------------------- Extras ---------------------------------------------------
'''
Convierte una cadena binaria en un `bytearray` agrupando bits en bytes.

Procedimiento:
- Divide la cadena de entrada en fragmentos de 8 bits cada uno, iterando desde el inicio hasta el final con un paso de 8.
- Para cada fragmento, concatena sus caracteres e interpreta el resultado
  como un número binario, convirtiéndolo a su equivalente decimal para almacenarlo en un `bytearray`.
'''
def mensaje_a_bytearray(entrada):
    mat = [entrada[i:i+8] for i in range(0, len(entrada), 8)]
    return bytearray(int("".join(byte for byte in fila), 2) for fila in mat)

'''
Verifica si una secuencia de bits cumple con un criterio de paridad.

Procedimiento:
- Convierte el `bytearray` a su representación binaria como cadena de 0s y 1s.
- Cuenta la cantidad total de unos en esa cadena.
- Si el criterio es paridad par, verifica que la cantidad de unos sea par.
- Si el criterio es paridad impar, verifica que la cantidad de unos sea impar.
- Devuelve True si la paridad es correcta y False en caso contrario.
'''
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

'''
Recupera el mensaje original desde una matriz protegida con paridad
horizontal y vertical, detectando y corrigiendo errores simples.

Procedimiento:
- Construye una matriz de bits a partir del bytearray recibido y verifica primero la coherencia de los bits de paridad cruzada (fila y columna de control).
- Revisa la paridad de cada fila y columna para detectar si existe un error, y si aparece exactamente uno, localiza su posición mediante la intersección entre la fila y la columna con paridad incorrecta.
- Ese bit se corrige usando una operación XOR.
- Finalmente, si no hubo errores o hubo un solo error corregible, se reconstruye el mensaje original extrayendo cada byte sin su bit de paridad.
'''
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

'''
Calcula la entropía de una fuente desde un mensaje codificado con palabras
de longitud variable.

Procedimiento:
- Contar la frecuencia de cada palabra código recorriendo el mensaje.
- Normalizar las frecuencias dividiendo por el total para obtener probabilidades.
- Calcular la entropía como Σ p * log2(1/p) y devolver tanto la entropía como la lista de probabilidades asociadas.
'''
def entropia_desde_mensaje_y_codigo(mensaje, lista_cod):
    # La codificación puede usar palabras de longitudes distintas, por lo que
    # no podemos asumir un salto fijo. Nos desplazamos por el mensaje reconociendo
    # el código que encaja en cada posición.

    # Inicializo el contador de frecuencias para cada palabra código.
    frecuencia_codigos = {codigo: 0 for codigo in lista_cod}

    i = 0
    # ordeno las palabras por longitud decreciente para intentar primero
    # las más largas (evita ambigüedades cuando unos códigos son prefijos de otros)
    codigos_ordenados = sorted(lista_cod, key=len, reverse=True)

    while i < len(mensaje):
        encontrado = False
        for codigo in codigos_ordenados:
            if mensaje.startswith(codigo, i):
                frecuencia_codigos[codigo] += 1
                i += len(codigo)
                encontrado = True
                break
        if not encontrado:
            # no se reconoce ningún código en esta posición; avanzamos uno
            # bit para no quedar en bucle. Esto debería ocurrir sólo si el
            # mensaje es inválido respecto al conjunto de códigos.
            i += 1

    total_codigos = sum(frecuencia_codigos.values())
    if total_codigos == 0:
        return 0.0, [0 for _ in lista_cod]

    probabilidades = {codigo: freq / total_codigos
                      for codigo, freq in frecuencia_codigos.items()}

    # construyo lista de probabilidades en el orden de lista_cod
    lista_p = [probabilidades[codigo] for codigo in lista_cod]

    # cálculo estándar de entropía
    import math
    entropia = -sum(p * math.log2(p) for p in probabilidades.values() if p > 0)
    return entropia, lista_p

'''
Explicación paso a paso (muy simple) para `probabilidades_max_rendimiento`:

1) Toma `lista_cod` — una lista de palabras código.
2) Para cada palabra mide su longitud `l` (cuántos símbolos tiene).
3) Calcula un peso como `1 / 2**l` (palabras más cortas → mayor peso).
4) Suma todos los pesos y divide cada peso por esa suma para normalizar.
5) El resultado son probabilidades que suman 1, en el mismo orden que `lista_cod`.

Ejemplo rápido: longitudes [1,2,2] → pesos [1/2,1/4,1/4] → probabilidades [0.5,0.25,0.25].
'''
def probabilidades_max_rendimiento(lista_cod):
    # longitudes de cada palabra código
    longitudes = [len(c) for c in lista_cod]
    
    # valores proporcionales a las probabilidades
    pesos = [1 / (2 ** l) for l in longitudes]
    
    # normalización
    total = sum(pesos)
    probabilidades = [w / total for w in pesos]
    
    return probabilidades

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
        resultado += bin(car)[2:]
    return resultado

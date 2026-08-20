from math import log2, log
import math

def alfabeto_y_probabilidades(texto):
    lista_alfabeto = list(set(texto))
    lista_alfabeto.sort()
    lista_cant = [0] * len(lista_alfabeto)
    lista_p = []

    for simbolo in texto:
        lista_cant[lista_alfabeto.index(simbolo)] += 1 # index devuelde el indice donde se encuentra un elemento de una lista
            
    total = sum(lista_cant)
    lista_p = [cant/total for cant in lista_cant]
    return lista_alfabeto, lista_p

def muestra_lista_con_n_decimales(lista, n):
    elementos = [f"{x:.{n}f}" for x in lista]
    print("[" + ", ".join(elementos) + "]")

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

def extension(alfabeto, lista_p, n):
    if n>1:
        alfabeto_aux, lista_aux = extension(alfabeto, lista_p, n-1)
        res_alf = [a + b for a in alfabeto_aux for b in alfabeto]
        res_p = [a * b for a in lista_aux for b in lista_p]
        return res_alf, res_p
    else:
        return alfabeto, lista_p

def vector_estacionario(mat, tol):
    n = len(mat)
    vec_act = [1.0 / n] * n
    sigue = True

    while sigue:
        vec_ant = vec_act
        vec_act = [sum((m * v) for m, v in zip(mat[i], vec_ant)) for i in range(len(mat))]

        j = 0
        while j < len(vec_act)-1   and   abs(vec_act[j] - vec_ant[j]) <= tol:
            j += 1

        sigue = j != len(vec_act)-1   or   abs(vec_act[j] - vec_ant[j]) > tol

    return vec_act

def entropia_matriz(mat, tol):
    vec_est = vector_estacionario(mat, tol)
    return sum(vec_est[i] * sum(p * log2(1 / p) for p in [fila[i] for fila in mat] if p > 0) for i in range(len(mat)))

decimales = 4
tol = 1e-3

# -------------------------------------------------------------
# ------------------------ Ejercicio 1) -----------------------
# -------------------------------------------------------------
print("-" * 51)
print("-" * 19, "Ejercicio 1)", "-" * 18)
print("-" * 51)

# ------------------------- Inciso a) -------------------------
print("\n" + "-" * 20, "Inciso a)", "-" * 20)

mensaje = ";;,;,;:,,,.;,,.,,,::,;;;,:;.,,;:,,,:..;,;;.,;,,.:;"
lista_a, lista_p = alfabeto_y_probabilidades(mensaje)

print("Alfabeto:", lista_a)
print("Probabilidades: ", end="")
muestra_lista_con_n_decimales(lista_p, decimales)

# ------------------------- Inciso b) -------------------------
print("\n" + "-" * 20, "Inciso b)", "-" * 20)

aux_alfabeto, mat = alfabeto_y_matriz(mensaje)
muestra_mat_con_n_decimales(mat, decimales)

# ------------------------- Inciso c) -------------------------
print("\n" + "-" * 20, "Inciso c)", "-" * 20)

print("Fuente con memoria:", verifica_fuente_con_memoria(mat, tol))

# ------------------------- Inciso d) -------------------------
print("\n" + "-" * 20, "Inciso d)", "-" * 20)

print(f"Entropia: {entropia(lista_p):.{decimales}f}")

# ------------------------- Inciso e) -------------------------
print("\n" + "-" * 20, "Inciso e)", "-" * 20)

a_ext, p_ext = extension(lista_a, lista_p, 2)

print(f"P(,;) = {p_ext[a_ext.index(",;")]:.{decimales}f}")
print(f"P(:.) = {p_ext[a_ext.index(":.")]:.{decimales}f}")
print(f"Entropia de la extension: {entropia(p_ext):.{decimales}f}")


# -------------------------------------------------------------
# ------------------------ Ejercicio 2) -----------------------
# -------------------------------------------------------------
print("\n\n" + "-" * 51)
print("-" * 19, "Ejercicio 2)", "-" * 18)
print("-" * 51)

# ------------------------- Inciso a) -------------------------
print("\n" + "-" * 20, "Inciso a)", "-" * 20)

mensaje = "-+-+*//++///*/-////+---////-+/+--+-+/-/+-+/-+*++//"
lista_a, lista_p = alfabeto_y_probabilidades(mensaje)

print("Alfabeto:", lista_a)
print("Probabilidades: ", end="")
muestra_lista_con_n_decimales(lista_p, decimales)

# ------------------------- Inciso b) -------------------------
print("\n" + "-" * 20, "Inciso b)", "-" * 20)

aux_alfabeto, mat = alfabeto_y_matriz(mensaje)
muestra_mat_con_n_decimales(mat, decimales)

# ------------------------- Inciso c) -------------------------
print("\n" + "-" * 20, "Inciso c)", "-" * 20)

print("Fuente con memoria:", verifica_fuente_con_memoria(mat, tol))

# ------------------------- Inciso d) -------------------------
print("\n" + "-" * 20, "Inciso d)", "-" * 20)

print(f"Entropia: {entropia_matriz(mat, tol):.{decimales}f}")

# ------------------------- Inciso e) -------------------------
print("\n" + "-" * 20, "Inciso e)", "-" * 20)

v_est = vector_estacionario(mat, tol)

muestra_lista_con_n_decimales(v_est, decimales)


# -------------------------------------------------------------
# ----------------------- Explicaciones -----------------------
# -------------------------------------------------------------

'''
--------------------------- Inciso a) -------------------------
Explicación del procedimiento de obtensión del alfabeto y las probabilidades de sus simbolos:

Procedimiento:
- Recopilo los símbolos distintos que aparecen en el texto.
- Cuento cuántas veces aparece cada símbolo.
- Divido cada conteo por la longitud total del texto para obtener la probabilidad de cada símbolo.
- Devuelvo el alfabeto y sus probabilidades correspondientes.

--------------------------- Inciso b) -------------------------
Explicación del procedimiento de obtensión de la matriz de transición de la fuente:

Procedimiento:
- Extraigo los símbolos únicos de la cadena y los ordeno.
- Recorro la cadena analizando pares consecutivos de símbolos.
- Cuento cuántas veces aparece cada transición (por ejemplo, cuántas veces aparece 'a' seguido de 'b').
- Divido cada conteo por la cantidad de veces que aparece el símbolo anterior para obtener las probabilidades.
- Obtengo el alfabeto y la matriz de transición armada con las probabilidades obtenidas.

--------------------------- Inciso c) -------------------------
Explicación del procedimiento de la verificación de si la fuente tiene memoria o no:

Datos a tener en cuenta:
- Una fuente sin memoria tiene transiciones uniformes (todos los valores iguales en cada columna).
- Una fuente con memoria tiene transiciones distintas (los valores varian según el símbolo anterior).

Procedimiento:
- Recorro cada columna de la matriz y calculo la diferencia entre el máximo y mínimo valor.
- Si esa diferencia supera la tolerancia `tol`, la fuente tiene memoria.

--------------------------- Inciso d) -------------------------
Explicación del procedimiento de obtensión de la entropía de la fuente:

Para el primer punto, que se tiene una fuente de memoria nula:
Procedimiento:
- Calculo la información de cada símbolo usando log2(1/p) y la multiplico por la probabilidad correspondiente.
- Finalmente sumo todos esos términos para obtener la entropía H = Σ p log2(1/p).

Para el segundo punto, que se tiene una fuente con memoria:
Procedimiento:
- Obtengo el vector estacionario con el procedimiento que explico en el inciso f).
- Para cada estado i calculo la entropía condicional asociada a las probabilidades de transición desde i: Σ p_{j|i} log2(1/p_{j|i}).
- Multiplico cada entropía condicional por la probabilidad estacionaria del estado i y sumo todo.

--------------------------- Inciso e) -------------------------
Explicación del procedimiento de obtensión de la extensión de orden 2 y su entropía:

En el primer punto, que se tiene una fuente de memoria nula:
Procedimiento:
- Si n=1 (n = orden de la extensión), devuelvo el alfabeto original.
- Si n>1, recursivamente creo palabras de longitud n concatenando cada palabra de la extensión anterior con cada símbolo del alfabeto.
- Por ejemplo, con alfabeto {a,b} y n=2 obtengo {aa, ab, ba, bb}.
- Las probabilidades de las palabras se calculan multiplicando las probabilidades de cada símbolo de la palabra.
- Una vez obtenidos el alfabeto y las probabilidades de las palabras de la extensión de orden 2, calculo la entropía igual que como lo expliqué anteriormente.

--------------------------- Inciso f) -------------------------
Explicación del procedimiento de obtensión del vector estacionario de la matriz de transición:

En el segundo punto, que se tiene una fuente con memoria:
Procedimiento:
- Inicializo el vector con distribución uniforme [1/n,...].
- Itero: calculo el nuevo vector multimplicando la matriz de transición por el vector anterior.
- Comparo el vector actual con el anterior elemento a elemento y si alguna diferencia supera la tolerancia, calculo un nuevo vector y vuelvo a comparar hasta que la diferencia máxima sea menor que la tolerancia.
- Cuando la diferencia máxima es menor que la tolerancia considero que convergió y devuelvo el vector estacionario.
'''


# -------------------------------------------------------------
# ------------------------- Análisis --------------------------
# -------------------------------------------------------------

'''
--------------------------- Inciso a) -------------------------
Análisis del alfabeto y las probabilidades de sus simbolos:
- En el primer punto se tiene un alfabeto de 4 simbolos [',', '.', ':', ';'] y el que mayor probabilidad de aparición tiene es el símbolo ',' con una probabilidad de 0.42.
- En el segundo punto se tiene un alfabeto de 4 simbolos ['*', '+', '-', '/'] y el que mayor probabilidad de aparición tiene es el símbolo '/' con una probabilidad de 0.4.

------------------------ Incisos b) y c) ----------------------
Análisis de la matriz de transición de la fuente y si es de momeria nula o no:
- En el primer punto se observa que como la probabilidad de aparición de cada símbolo no depende del anterior (columnas iguales), se estima que la fuente es de memoria nula.
- En el segundo punto se observa que como la probabilidad de aparición de cada símbolo depende del anterior (columnas notablemente diferentes), se estima que la fuente tiene memoria.

------------------------ Incisos d) y e) ----------------------
Análisis de la entropía de la fuente:

En el primer punto, que se tiene una fuente de memoria nula:
- La entropía de la fuente es menor que la entropía de la extensión ya que una extensión de orden n>1 captura más información sobre las dependencias entre símbolos, y por lo tanto tiene una entropía mayor.

En el segundo punto, que se tiene una fuente con memoria:
- La entropía de la fuente con memoria es menor que la entropía de la fuente sin memoria ya que la memoria introduce dependencias entre símbolos y reduce la incertidumbre, lo que a su vez reduce la entropía.

--------------------------- Inciso f) -------------------------
Análisis del vector estacionario de la matriz de transición:
- El vector estacionario representa la distribución de probabilidad a largo plazo de los estados de la fuente. En el segundo punto, se observa que el vector estacionario tiene valores distintos para cada símbolo, lo que refleja la influencia de la memoria en la distribución de probabilidad de los estados.
'''

def f_alfabeto(lista_cod):
    return sorted(list(set("".join(lista_cod))))
    
def entropia_baseR(lista_cod, lista_p):
    r = len(set("".join(lista_cod)))
    return sum((p * log(1/p, r)) for p in lista_p)

def f_longitudes(lista_cod):
    return [len(cod) for cod in lista_cod]

def longitud_media(lista_cod, lista_p):
    lista_long = f_longitudes(lista_cod)
    return sum(p*l for p,l in zip(lista_p, lista_long))

def sumatoria_kraft(lista_cod):
    lista_long = f_longitudes(lista_cod)
    r = len(set("".join(lista_cod))) # "".join para hacer la cadena de todos los caracteres de la lista de codigos y set para sacar los repetidos
    return sum(1/r**l for l in lista_long)

def es_singular(lista_cod):
    return len(lista_cod) != len(set(lista_cod))

def es_instantaneo(lista_cod):
    if len(lista_cod) != len(set(lista_cod)): # si es singular => no es instantaneo
        return False
    else:
        for codigo in lista_cod:
            for i in range(1, len(codigo)):
                if codigo[:i] in lista_cod: # se fija si en lista_cod hay un elemento (prefijo) que este fomado por los primeros i caracteres de codigo
                    return False
        return True
    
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

def es_compacto(lista_cod, lista_p):
    if es_instantaneo(lista_cod):
        r = len(set("".join(lista_cod)))
        for cod, p in zip(lista_cod, lista_p):
            if len(cod) > math.ceil(math.log(1/p, r)):
                return False
        return True
    else:
        return False

# -------------------------------------------------------------
# ------------------------ Ejercicio 3) -----------------------
# -------------------------------------------------------------
print("\n\n" + "-" * 51)
print("-" * 19, "Ejercicio 3)", "-" * 18)
print("-" * 51)

lista_cod = [";.", ",", ".:", ":", ",:"] # Palabras código de la fuente
lista_p = [0.15, 0.25, 0.05, 0.45, 0.1]

# ------------------------- Inciso a) -------------------------
print("\n" + "-" * 20, "Inciso a)", "-" * 20)

lista_a = f_alfabeto(lista_cod)
print("Alfabeto:", lista_a)

# ------------------------- Inciso b) -------------------------
print("\n" + "-" * 20, "Inciso b)", "-" * 20)

print(f"Entropia: {entropia_baseR(lista_cod, lista_p):.{decimales}f}")
print(f"Longitud media: {longitud_media(lista_cod, lista_p):.{decimales}f}")

# ------------------------- Inciso c) -------------------------
print("\n" + "-" * 20, "Inciso c)", "-" * 20)

print(f"Sumatoria de Kraft: {sumatoria_kraft(lista_cod):.{decimales}f}")

# ------------------------- Inciso d) -------------------------
print("\n" + "-" * 20, "Inciso d)", "-" * 20)

print("Es singular:", es_singular(lista_cod))
print("Es instantaneo:", es_instantaneo(lista_cod))
print("Es univocamente decodificable:", es_univocamente_decodificable_con_pasos(lista_cod))
# Es no singular

# ------------------------- Inciso e) -------------------------
print("\n" + "-" * 20, "Inciso e)", "-" * 20)

print("Es compacto:", es_compacto(lista_cod, lista_p))

# ------------------------- Inciso e) -------------------------
'''
Paso a paso de Sardinas-Patterson:
Paso 1: [':']
'''

# -------------------------------------------------------------
# ------------------------ Ejercicio 4) -----------------------
# -------------------------------------------------------------
print("\n\n" + "-" * 51)
print("-" * 19, "Ejercicio 4)", "-" * 18)
print("-" * 51)

lista_cod = [",;", ";", ":.", ".", ",:"] # Palabras código de la fuente
lista_p = [0.15, 0.25, 0.05, 0.45, 0.1]

# ------------------------- Inciso a) -------------------------
print("\n" + "-" * 20, "Inciso a)", "-" * 20)

lista_a = f_alfabeto(lista_cod)
print("Alfabeto:", lista_a)

# ------------------------- Inciso b) -------------------------
print("\n" + "-" * 20, "Inciso b)", "-" * 20)

print(f"Entropia: {entropia_baseR(lista_cod, lista_p):.{decimales}f}")
print(f"Longitud media: {longitud_media(lista_cod, lista_p):.{decimales}f}")

# ------------------------- Inciso c) -------------------------
print("\n" + "-" * 20, "Inciso c)", "-" * 20)

print(f"Sumatoria de Kraft: {sumatoria_kraft(lista_cod):.{decimales}f}")

# ------------------------- Inciso d) -------------------------
print("\n" + "-" * 20, "Inciso d)", "-" * 20)

print("Es singular:", es_singular(lista_cod))
print("Es instantaneo:", es_instantaneo(lista_cod))
print("Es univocamente decodificable:", es_univocamente_decodificable_con_pasos(lista_cod))
# Es instantaneo

# ------------------------- Inciso e) -------------------------
print("\n" + "-" * 20, "Inciso e)", "-" * 20)

print("Es compacto:", es_compacto(lista_cod, lista_p))

# ------------------------- Inciso e) -------------------------
# No se uso Sardinas-Patterson ya que es instantaneo.


# -------------------------------------------------------------
# ----------------------- Explicaciones -----------------------
# -------------------------------------------------------------

'''
--------------------------- Inciso a) -------------------------
Explicación del procedimiento de obtensión del alfabeto de la fuente:
- Recopilo los símbolos distintos que aparecen en las palabras código.
- Ordeno esos símbolos alfabéticamente.
- Devuelvo el alfabeto ordenado.

--------------------------- Inciso b) -------------------------
Explicación del procedimiento de obtensión de la entropía y longitud media del código:

Procedimiento de entropía:
- Calculo r como el tamaño del alfabeto del código (número de símbolos distintos usados en las palabras).
- Calculo la información de cada símbolo usando log2(1/p) y las multiplico por la probabilidad correspondiente.
- Finalmente sumo todos esos términos para obtener la entropía H = Σ p log2(1/p).

Procedimiento de longitud media:
- Obtengo las longitudes de cada palabra.
- Multiplico cada longitud por la probabilidad correspondiente y sumo todo.
- Devuelvo la longitud media esperada por símbolo.

--------------------------- Inciso c) -------------------------
Explicación del procedimiento de verificación de la inecuación de Kraft-McMillan:
- Obtengo las longitudes de cada palabra.
- Calculo r como el tamaño del alfabeto del código.
- Calculo la sumatoria de Kraft usando la fórmula Σ 1/r^l, donde l es la longitud de cada palabra.
- Devuelvo el resultado de la sumatoria de Kraft.

--------------------------- Inciso d) -------------------------
Explicación del procedimiento de la clasificación del código:

Procedimiento de verificación de si es singular:
- Para verificar si el código es singular, comparo la cantidad de palabras código con la cantidad de palabras código distintas. Si son diferentes, el código es singular.

Procedimiento de verificación de si es instantáneo:
- Para verificar si el código es instantáneo, primero verifico si es singular (si es singular, no es instantáneo). Si no es singular, verifico si alguna palabra código es prefijo de otra. Si alguna palabra código es prefijo de otra, el código no es instantáneo. Si ninguna palabra código es prefijo de otra, el código es instantáneo.

Procedimiento de verificación de si es unívocamente decodificable:
- Si el código es instantáneo entonces es unívocamente decodificable.
- Si no, inicializo un conjunto S como vacío y una lista con las palabras código.
- Iterativamente construyo ese conjunto S comparando cada código de la lista actual con la original y agregando en el conjunto S los sufijos de los códigos de la lista original que tienen como prefijo a algún código de la lista actual.
- Si en alguna iteración el conjunto S es vacío o ya había aparecido antes, el código es unívocamente decodificable.
- Si en el conjunto S aparece alguna palabra que también está en la lista original de códigos, el código no es unívocamente decodificable.

--------------------------- Inciso e) -------------------------
Explicación del procedimiento de verificación de si el código es compacto:
- Verifico que el código sea instantáneo, si no lo es, no puedo ser compacto.
- Si es instantaneo, calculo r como el tamaño del alfabeto del código.
- Para cada palabra código comparo su longitud con la información que aporta redondeada hacia arriba (techo de log(1/p) en base r).
- Si para todas las palabras código la longitud es menor o igual a la información redondeada hacia arriba, el código es compacto, si no es falso.

--------------------------- Inciso f) -------------------------
Paso a paso de Sardinas-Patterson (solo se uso en el primer caso):
Paso 1: [':']
'''


# -------------------------------------------------------------
# ------------------------- Análisis --------------------------
# -------------------------------------------------------------

'''
--------------------------- Inciso a) -------------------------
Análisis del alfabeto de la fuente:
- En ambos puntos se obtiene el mismo alfabeto de 4 simbolos: [',', '.', ':', ';'].

--------------------------- Inciso b) -------------------------
Análisis de la entropía y longitud media del código:
- En los dos códigos, la entropía es menor que la longitud media, lo que indica que el código no es eficiente en términos de la cantidad de información que aporta cada símbolo en relación a su longitud, ya que si la entropía es baja, es porque aporta poca información la ocurrencia de cada símbolo, es decir, que es muy probable que aparezca cada símbolo, y si la longitud media es alta, se necesitan muchas palabras código para representar cada símbolo, lo que hace que el código no sea eficiente.

--------------------------- Inciso c) -------------------------
Análisis de la inecuación de Kraft-McMillan:
- En ambos códigos, la sumatoria de Kraft es menor que 1, lo que indica que con esas longitudes se puede formar al menos un código instantáneo y/o unívocamente decodificable.

--------------------------- Inciso d) -------------------------
Análisis de la clasificación del código:
- En el primer punto, el código no es singular, instantáneo ni unívocamente decodificable, por lo que no tiene palabras código repetidas pero no se puede decodificar.
- En el segundo punto, el código no es singular, es instantáneo y por lo tanto es unívocamente decodificable, por lo que se puede decodificar sin necesidad de mirar símbolos futuros.

--------------------------- Inciso e) -------------------------
Análisis de la verificación de si el código es compacto:
- En el primer punto, el código no es compacto ya que no es instantáneo.
- En el segundo punto, el código es compacto ya que es instantáneo y cumple con la condición de que la longitud de cada palabra código es menor o igual a la información redondeada hacia arriba. Que sea compacto implica que ocupa el menor espacio posible y que por ende, va a tener una transmisión más rápida.
'''
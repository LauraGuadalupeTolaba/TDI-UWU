import math

# Función para obtener la entropía de una fuente a partir de sus palabras código y un mensaje codificado
'''
Calcula la entropía de una fuente desde un mensaje codificado con palabras
de longitud variable.

Procedimiento:
- Contar la frecuencia de cada palabra código recorriendo el mensaje.
- Normalizar las frecuencias dividiendo por el total para obtener probabilidades.
- Calcular la entropía como Σ p * log2(1/p) y devolver tanto la entropía
  como la lista de probabilidades asociadas.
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

def entropia_baseR(lista_cod, lista_p):
    r = len(set("".join(lista_cod)))
    return sum((p * math.log(1/p, r)) for p in lista_p if p > 0)

def f_longitudes(lista_cod):
    return [len(cod) for cod in lista_cod]

def longitud_media(lista_cod, lista_p):
    lista_long = f_longitudes(lista_cod)
    return sum(p*l for p,l in zip(lista_p, lista_long))

def f_rendimiento(lista_cod, lista_p, orden_extension=1):
    return orden_extension * entropia_baseR(lista_cod, lista_p) / longitud_media(lista_cod, probabilidades_extension(lista_p, orden_extension))

def probabilidades_extension(lista_p, n):
    if n>1:
        lista_aux = probabilidades_extension(lista_p, n-1)
        res_p = [a * b for a in lista_aux for b in lista_p]
        return res_p
    else:
        return lista_p

def f_redundancia(lista_cod, lista_p, orden_extension=1):
    return 1 - orden_extension * entropia_baseR(lista_cod, lista_p) / longitud_media(lista_cod, probabilidades_extension(lista_p, orden_extension))

# Alfabeto fuente = ['A', 'B', 'C', 'D']
mensaje = "1100111001111001"
lista_cod = ["11", "01", "00", "10"] # Palabras código para la fuente

entropia, lista_p = entropia_desde_mensaje_y_codigo(mensaje, lista_cod)
print("Entropía de la fuente:", entropia)
print("Probabilidades de cada palabra código:", lista_p)


print(f"Longitud media: {longitud_media(lista_cod, lista_p):.{4}f}")

print(f"Rendimiento: {f_rendimiento(lista_cod, lista_p):.{4}f}")

print(f"Redundancia: {f_redundancia(lista_cod, lista_p):.{4}f}")



def probabilidades_max_rendimiento(lista_cod):
    """
    Dada una lista de palabras código (lista de strings),
    devuelve las probabilidades que maximizan el rendimiento
    usando p_i = (1 / 2^l_i) / sum(1 / 2^l_j).
    """
    # longitudes de cada palabra código
    longitudes = [len(c) for c in lista_cod]
    
    # valores proporcionales a las probabilidades
    pesos = [1 / (2 ** l) for l in longitudes]
    
    # normalización
    total = sum(pesos)
    probabilidades = [w / total for w in pesos]
    
    return probabilidades

lista_cod = ["0", "10", "110", "111"]
probabilidades_optimas = probabilidades_max_rendimiento(lista_cod)
print("Probabilidades que maximizan el rendimiento:", probabilidades_optimas)



def mensaje_a_binario(mensaje):
    resultado = ""
    for car in mensaje:
        resultado += bin(car)[2:]
    return resultado
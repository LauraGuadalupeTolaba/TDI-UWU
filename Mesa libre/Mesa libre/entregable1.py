import math

def f_longitudes(lista_cod):
    return [len(cod) for cod in lista_cod]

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
    
def entropia_desde_mensaje_y_codigo(mensaje, lista_cod):
    frecuencia_codigos = {codigo: 0 for codigo in lista_cod}
    i = 0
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
            i += 1

    total_codigos = sum(frecuencia_codigos.values())
    if total_codigos == 0:
        return 0.0, [0 for _ in lista_cod]

    probabilidades = {codigo: freq / total_codigos
                      for codigo, freq in frecuencia_codigos.items()}

    lista_p = [probabilidades[codigo] for codigo in lista_cod]
    entropia = -sum(p * math.log2(p) for p in probabilidades.values() if p > 0)

    return entropia, lista_p

def muestra_lista_con_n_decimales(lista, n):
    elementos = [f"{x:.{n}f}" for x in lista]
    print("[" + ", ".join(elementos) + "]")

def probabilidades_extension(lista_p, n):
    if n>1:
        lista_aux = probabilidades_extension(lista_p, n-1)
        res_p = [a * b for a in lista_aux for b in lista_p]
        return res_p
    else:
        return lista_p

def entropia_baseR(lista_cod, lista_p):
    r = len(set("".join(lista_cod)))
    return sum((p * math.log(1/p, r)) for p in lista_p if p > 0)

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

def longitud_media(lista_cod, lista_p):
    lista_long = f_longitudes(lista_cod)
    return sum(p*l for p,l in zip(lista_p, lista_long))

def f_rendimiento(lista_cod, lista_p, orden_extension=1):
    return orden_extension * entropia_baseR(lista_cod, lista_p) / longitud_media(lista_cod, probabilidades_extension(lista_p, orden_extension))

# Alfabeto fuente = ['A', 'B', 'C', 'D']
lista_cod = ["01", "10", "11", "00"] # Palabras código para la fuente

# ------------------------- Inciso a) -------------------------
print("-" * 20, "Inciso a)", "-" * 20)

print("Sumatoria de Kraft-McMillan:", sumatoria_kraft(lista_cod))

# ------------------------- Inciso b) -------------------------
print("\n" + "-" * 20, "Inciso b)", "-" * 20)

print("Es singular:", es_singular(lista_cod))
print("Es instantaneo:", es_instantaneo(lista_cod))

# ------------------------- Inciso c) -------------------------
print("\n" + "-" * 20, "Inciso c)", "-" * 20)

mensaje = "0110110011011000"
entropia, lista_p = entropia_desde_mensaje_y_codigo(mensaje, lista_cod)

print(f"Entropia: {entropia:.4f}")
print("Probabilidades:", end=" ")
muestra_lista_con_n_decimales(lista_p, 4)

# ------------------------- Inciso d) -------------------------
print("\n" + "-" * 20, "Inciso d)", "-" * 20)

lista_p_ext = probabilidades_extension(lista_p, 3)

print("Probabilidades de la extension:", end=" ")
muestra_lista_con_n_decimales(lista_p_ext, 4)
print(f"Entropia de la extension: {entropia_baseR(lista_cod, lista_p_ext):.4f}") # Use las palabras código de la fuente ya que solo se utilizan para obtener el alfabeto fuente

# ------------------------- Inciso e) -------------------------
print("\n" + "-" * 20, "Inciso e)", "-" * 20)

lista_cod_ext = huffman(lista_p_ext)
print("Palabras código de la extensión:", lista_cod_ext)

# ------------------------- Inciso f) -------------------------
print("\n" + "-" * 20, "Inciso f)", "-" * 20)

print(f"Longitud media: {longitud_media(lista_cod, lista_p):.{4}f}")
print(f"Longitud media de la extensión: {longitud_media(lista_cod_ext, lista_p_ext):.{4}f}\n")

print(f"Rendimiento: {f_rendimiento(lista_cod, lista_p):.{4}f}")
print(f"Rendimiento de la extensión: {f_rendimiento(lista_cod_ext, lista_p, 3):.{4}f}\n")
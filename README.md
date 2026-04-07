# ☀️ Sistema de Gestión de Paneles Solares — Granja Fotovoltaica

## Información del Proyecto

| Campo            | Detalle                                                   |
|------------------|-----------------------------------------------------------|
| **Materia**      | Estructuras de Datos                                      |
| **Docente**      | Jhonatan Andres Mideros Narvaez                           |
| **Universidad**  | Universidad Cooperativa de Colombia                       |
| **Semestre**     | Cuarto                                                    |
| **Fecha**        | Abril 07, 2026                                            |
| **Lenguaje**     | Python 3.10+                                              |
| **Estructura**   | Lista Doblemente Enlazada (Doubly Linked List)            |
| **Interfaz**     | Tkinter (Frontend en Español)                             |

---

## Caso de Estudio

**Problemática real:** En una granja fotovoltaica, los paneles solares están
conectados en circuitos en serie/paralelo. Cuando un panel falla, debe ser
aislado o reemplazado **sin detener el resto del circuito**. Además, los
técnicos necesitan navegar entre paneles (anterior/siguiente) para realizar
inspecciones secuenciales.

**Solución con Lista Doblemente Enlazada:**
Cada panel solar es un **nodo** de la lista doble. Esta estructura permite:

- ✅ Eliminar un panel dañado reconectando vecinos en **O(1)**
- ✅ Navegar ← anterior / siguiente → entre paneles
- ✅ Insertar un panel nuevo en cualquier posición del circuito
- ✅ Aislar paneles en falla sin interrumpir la cadena
- ✅ Reemplazar paneles deteriorados manteniendo el orden del circuito

---

## Estructura del Proyecto

```
granja_solar_proyecto/
│
├── granja_solar.py       ← Archivo principal (todo en un solo archivo)
├── requirements.txt      ← Dependencias (solo librería estándar)
├── README.md             ← Este archivo
└── ejecutar.bat          ← Acceso directo para Windows
```

---

## Requisitos del Sistema

| Requisito        | Versión mínima      |
|------------------|---------------------|
| Python           | 3.10 o superior     |
| tkinter          | Incluido con Python |
| Sistema operativo| Windows / macOS / Linux |

---

## Instalación y Ejecución

### Windows

**Opción 1 — Doble clic:**
```
Ejecutar el archivo:  ejecutar.bat
```

**Opción 2 — Terminal (CMD o PowerShell):**
```cmd
python granja_solar.py
```

**Opción 3 — Si Python no está en el PATH:**
```cmd
py granja_solar.py
```

---

### macOS

```bash
python3 granja_solar.py
```

Si tkinter no está disponible:
```bash
brew install python-tk
```

---

### Linux (Ubuntu / Debian)

**1. Instalar tkinter si no está disponible:**
```bash
sudo apt update
sudo apt install python3-tk
```

**2. Ejecutar el proyecto:**
```bash
python3 granja_solar.py
```

---

### Verificar que Python está instalado correctamente

```bash
python3 --version        # Debe mostrar 3.10 o superior
python3 -c "import tkinter; print('tkinter OK')"
```

---

## Arquitectura del Código (4 Capas)

```
granja_solar.py
│
├── DOMAIN LAYER          ← Modelos de datos
│   ├── PanelStatus       (Enum: ACTIVO, DEGRADADO, FALLA, AISLADO, REEMPLAZADO)
│   └── SolarPanel        (Dataclass con propiedades calculadas)
│
├── DATA STRUCTURE LAYER  ← Lista Doblemente Enlazada
│   ├── PanelNode         (Nodo: panel + punteros prev/next)
│   └── SolarCircuit      (Lista doble con nodos centinela + cursor de navegación)
│
├── SERVICE LAYER         ← Lógica de negocio
│   ├── PanelFactory      (Crea paneles con datos realistas)
│   └── FarmService       (Aislar, reemplazar, simular ciclos)
│
└── UI LAYER              ← Interfaz gráfica en Español
    ├── StatsBar          (Barra de estadísticas global)
    ├── CircuitView       (Vista del circuito — nodos de la lista)
    ├── PanelCard         (Tarjeta visual de cada panel)
    ├── DetailPanel       (Detalle del panel seleccionado)
    ├── ControlPanel      (Botones de acción)
    ├── LogView           (Registro de eventos)
    └── SolarFarmApp      (Controlador principal)
```

---

## Operaciones de la Lista Doblemente Enlazada

| Operación            | Método en código          | Complejidad |
|----------------------|---------------------------|-------------|
| Agregar al final     | `circuit.append()`        | O(1)        |
| Agregar al inicio    | `circuit.prepend()`       | O(1)        |
| Insertar en posición | `circuit.insert_after()`  | O(n) búsqueda + O(1) |
| Eliminar panel       | `circuit.remove()`        | O(n) búsqueda + O(1) |
| Navegar al siguiente | `circuit.navigate_next()` | O(1)        |
| Navegar al anterior  | `circuit.navigate_previous()` | O(1)    |
| Total de paneles     | `circuit.size`            | O(1)        |
| Producción total     | `circuit.total_output_kw()` | O(n)      |

---

## Funcionalidades de la Interfaz

| Botón               | Función                                         |
|---------------------|-------------------------------------------------|
| ◀ Panel Anterior    | Navega al panel previo en el circuito           |
| Panel Siguiente ▶   | Navega al panel siguiente en el circuito        |
| + Agregar Panel     | Añade un nuevo panel después del seleccionado   |
| ⚡ Aislar Panel      | Desconecta el panel sin eliminarlo              |
| ↺ Reemplazar Panel  | Reemplaza el panel actual por uno nuevo         |
| ✕ Eliminar Panel    | Elimina el panel y reconecta los vecinos        |
| ▶ Simular Ciclo     | Simula variaciones de producción y degradación  |

---

## Buenas Prácticas Implementadas (2026)

- ✅ **Clean Code** — nombres descriptivos en inglés, funciones con una sola responsabilidad
- ✅ **Separación de capas** — Domain / Data Structure / Service / UI
- ✅ **Nodos centinela** — eliminan casos borde con NULL en la lista doble
- ✅ **Counter de tamaño** — `size` en O(1) sin recorrer la lista
- ✅ **Limpieza de punteros** — `node.next = None` al eliminar (previene memory leaks)
- ✅ **Invariante de simetría** — `node.next.prev is node` siempre se cumple
- ✅ **Dataclasses** — modelos de datos limpios con `@dataclass`
- ✅ **Enums** — estados del panel bien definidos con `Enum`
- ✅ **Type hints** — tipos declarados en todas las funciones
- ✅ **POO** — 14 clases, 72 métodos, herencia de widgets Tkinter

---

## Estadísticas del Código

| Métrica              | Valor  |
|----------------------|--------|
| Líneas de código     | ~1170  |
| Clases               | 14     |
| Métodos              | 72     |
| Capas arquitectónicas| 4      |
| Dependencias externas| 0      |

---

*Universidad Cooperativa de Colombia — Estructuras de Datos — 2026*

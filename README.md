# 🖥️ SetupRank AI — Bot de Discord Analizador de Setups

**SetupRank AI** es un bot de Discord impulsado por visión artificial que analiza fotografías de escritorios y *setups* de PC, los clasifica automáticamente según su estética, les asigna una puntuación del **1 al 100**, ofrece consejos personalizados y mantiene un sistema competitivo de rankings y duelos dentro del servidor.

---

## 📖 Descripción

El bot utiliza un modelo de aprendizaje profundo entrenado en **Google Teachable Machine** (exportado a formato Keras/TensorFlow) integrado con `discord.py` mediante **Comandos Slash (`/`)**. 

### ¿Cómo funciona por dentro?
1. **Procesamiento de imagen:** Cuando un usuario sube una fotografía mediante el comando `/analizar`, el bot la descarga temporalmente, la convierte a RGB, la recorta y redimensiona a `224x224` píxeles y normaliza los valores de los píxeles entre `-1` y `1`.
2. **Clasificación con IA:** El modelo neuronal evalúa la imagen y determina la probabilidad de pertenencia entre cuatro categorías principales:
   * **Minimalista:** Espacios limpios, tonos neutros y orden visual.
   * **RGB:** Iluminación LED intensa, estética *gamer* y colores neón.
   * **Cozy:** Ambientes cálidos, madera, plantas e iluminación tenue.
   * **Caos:** Escritorios saturados o con gestión de cables desordenada.
3. **Sistema de puntuación y consejos:** Según la categoría ganadora y el porcentaje de seguridad del modelo, el bot calcula una nota del **1 al 100** (penalizando el desorden en la categoría *Caos* y premiando la pureza de estilo en las demás) y selecciona un consejo práctico adaptado al nivel del usuario.
4. **Persistencia de datos:** Los mejores puntajes de cada miembro se almacenan por servidor en una base de datos local **SQLite (`rankings.db`)**, permitiendo consultar tablas de posiciones y realizar comparaciones directas.

---

## 🛠️ Comandos Disponibles

| Comando | Parámetros | Descripción |
| :--- | :--- | :--- |
| `/analizar` | `imagen` (Obligatorio) | Analiza la foto de tu setup, muestra su categoría, puntaje, seguridad de la IA y un consejo para mejorar. |
| `/ranking` | `categoria` (Opcional) | Muestra el Top 10 del servidor (general o filtrado por *Minimalista*, *RGB*, *Cozy* o *Caos*). |
| `/comparar` | `rival` (Obligatorio) | Enfrenta tu puntaje registrado contra el de otro miembro del servidor para ver quién gana. |

---

## 📸 Capturas de Pantalla

*(Reemplaza los enlaces de ejemplo con capturas reales de tu bot funcionando en Discord)*

### Análisis de un setup (`/analizar`)
![Ejemplo de análisis de setup](https://placeholder.com)

### Ranking del servidor (`/ranking`)
![Ejemplo de ranking](https://placeholder.com)

---

## 🚀 Instalación y Uso Local

1. **Clona este repositorio:**
   ```bash
   git clone https://github.com
   cd TU_REPOSITORIO
   ```

2. **Crea y activa un entorno virtual:**
   ```bash
   python -m venv .venv
   # En Windows:
   .\.venv\Scripts\activate
   # En Linux/Mac:
   source .venv/bin/activate
   ```

3. **Instala las dependencias:**
   ```bash
   pip install discord.py tensorflow pillow numpy tf-keras
   ```

4. **Configura tu Token:**
   Abre `main.py` y reemplaza `"TU_TOKEN_DE_DISCORD_AQUI"` con el token de tu aplicación obtenida en el [Discord Developer Portal](https://discord.com).

5. **Ejecuta el bot:**
   ```bash
   python main.py
   ```
Nota del creador: Para una mayor precisión mejore el keras entrenándolo usted mismo, esta edición es tan solo una beta
---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT — consulta el archivo [LICENSE](LICENSE) para más detalles.

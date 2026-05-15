# 🧩 EcoBottle — Desnormalización y Creación de Dashboard
**Autor:** Juan Ignacio Castillo  

---

## 1️⃣ Introducción y Objetivos

El objetivo principal de este trabajo práctico es **diseñar e implementar un mini–ecosistema de datos comercial (online + offline)** para la empresa *EcoBottle AR*, aplicando un modelo de datos **estrella** siguiendo la metodología **Kimball**.  

El proyecto incluye el desarrollo de un **proceso ETL completo en Python**, la **creación de un Data Warehouse (DW)** con datos desnormalizados y la construcción de un **dashboard interactivo en Looker Studio**.

El tablero permitirá analizar KPIs clave del negocio:
- 💰 **Ventas Totales**
- 👥 **Usuarios Activos**
- 🧾 **Ticket Promedio**
- 💬 **Net Promoter Score (NPS)**
- 🗺️ **Ventas por Provincia**
- 🏆 **Ranking mensual por producto**

---

## 2️⃣ Flujo de Datos (ETL)

El proceso ETL fue desarrollado en **Python** y se encuentra orquestado en el archivo `main.py`.  
Cada script del directorio `ETL/Transform/` genera una tabla dimensión o de hechos en el directorio `Data Warehouse/`.

### 📁 Estructura general

```
ETL/
├── Extract/
├── Load/
└── Transform/
├── build_dim_address.py
├── build_dim_customer.py
├── build_dim_channel.py
├── build_dim_store.py
├── build_dim_products.py
├── build_fact_order.py
├── build_fact_order_item.py
├── build_fact_payment.py
├── build_fact_shipment.py
├── build_fact_web_session.py
├── build_fact_nps_response.py
└── build_one_big_table.py    <-- Esto se explicará más adelante
```
## 🗄️ Base de Datos Relacional (OLTP) – Diagrama ER

Antes de realizar el proceso de desnormalización y modelado dimensional, el proyecto parte de una **base de datos transaccional (OLTP).**
Este modelo representa cómo la información se almacena y gestiona en las operaciones diarias de EcoBottle (ventas, productos, clientes, pagos, envíos y actividad digital).
![DER](assets/DER.png)


## 🧩 Modelado Dimensional (Esquemas Estrella)

El modelo de datos se diseñó siguiendo la metodología **Kimball** (modelo en estrella), donde las tablas de hechos centralizan las métricas cuantitativas y las dimensiones aportan el contexto descriptivo.  
Cada esquema estrella representa un proceso de negocio de *EcoBottle*.

---

### 🟦 Modelo Estrella — Ventas (`Fact_order`)
![Modelo de Ventas](assets/order.png)

Representa las transacciones de venta registradas tanto en tiendas físicas como en el canal online.  
Permite analizar indicadores como **ventas totales**, **ticket promedio**, **ventas por canal** y **rendimiento de cada sucursal**.

---

### 🟩 Modelo Estrella — Ítems de Pedido (`Fact_order_item`)
![Modelo de Ítems](assets/order_item.png)

Detalle de los productos incluidos en cada orden.  
Permite estudiar el **mix de productos vendidos**, la **cantidad total por SKU** y los **productos con mayor rotación**.

---

### 🟧 Modelo Estrella — Pagos (`Fact_payment`)
![Modelo de Pagos](assets/payment.png)

Centraliza los pagos asociados a cada orden, incluyendo el método, estado y monto.  
Permite calcular métricas de **efectividad de pago**, **tiempo medio hasta el cobro** y **participación por medio de pago**.

---

### 🟥 Modelo Estrella — Envíos (`Fact_shipment`)
![Modelo de Envíos](assets/shipment.png)

Registra los envíos realizados a clientes, con información sobre el **carrier**, **fecha de despacho** y **fecha de entrega**.  
Permite medir la **eficiencia logística**, el **porcentaje de entregas a tiempo** y los **tiempos promedio de entrega**.

---

### 🟪 Modelo Estrella — Sesiones Web (`Fact_web_session`)
![Modelo de Sesiones Web](assets/web_sessions.png)

Describe las sesiones iniciadas por clientes en los canales digitales de la marca.  
Permite analizar la **actividad digital**, la **duración media de las sesiones**, el **uso por dispositivo** y el **rendimiento de cada fuente de tráfico**.

---

### 🟫 Modelo Estrella — NPS (`Fact_nps_response`)
![Modelo NPS](assets/NPS.png)

Contiene los resultados de encuestas de satisfacción de clientes (Net Promoter Score).  
Permite evaluar la **fidelización**, los **comentarios de usuarios** y el desempeño del **servicio al cliente** por canal y período temporal.

---

## 🧩 One Big Table (OBT) — Justificación y Uso

Si bien se diseñó un modelo dimensional completo con múltiples **tablas de hechos y dimensiones**, para la construcción del dashboard se implementó una **One Big Table (OBT)** que consolida los datos relevantes en una sola tabla.

### ¿Por qué se utilizó una OBT?

Looker Studio **no está optimizado para realizar joins complejos en tiempo de consulta**, especialmente cuando se trabaja con múltiples tablas de hechos. Esto puede generar:

- Problemas de duplicación en métricas
- Lentitud en la carga de visualizaciones
- Filtros que no impactan de forma consistente
- Dificultad para calcular KPIs cruzando hechos distintos

### Ventajas de la OBT en este caso

| Ventaja | Descripción |
|--------|-------------|
| **Simplicidad en el Dashboard** | Todos los campos relevantes están ya unidos → no hay ambigüedad en las métricas. |
| **Mejor rendimiento** | Looker Studio consulta **una sola tabla**, reduciendo tiempos de carga. |
| **Filtros universales** | Filtros de *fecha*, *canal*, *provincia* y *producto* aplican correctamente en todas las visualizaciones. |
| **Menor complejidad lógica** | Las métricas (Ventas Totales, Ticket, NPS, etc.) se calculan directamente sin joins adicionales. |

### Conclusión

> Se utilizó una OBT porque el objetivo principal del tablero es **explorar y comunicar información de negocio de manera rápida, clara y flexible**, priorizando la **simplicidad y la performance** sobre la normalización completa durante la fase analítica.

---

## 📊 Dashboard — Looker Studio

El dashboard fue construido en **Looker Studio**, tomando como fuente la **One Big Table** generada desde el Data Warehouse.

### Filtros incluidos
- **Período** (`date_ord`)
- **Canal de Venta** (`channel_name`)
- **Provincia** (`province_name_shipaddr`)
- **Producto** (`product_name`)

### Visualizaciones principales
- **Tarjetas de Métricas:** Ventas Totales, Usuarios Activos, Ticket Promedio, NPS.
- **Ventas Mensuales:** Serie temporal por fecha de orden.
- **Usuarios Activos por Período:** Conteo de sesiones únicas.
- **Ventas por Provincia:** Gráfico comparativo regional.
- **Ranking Mensual por Producto:** Barra ordenada por revenue.
- **NPS Promedio:** Resultado global y tendencia.

### Captura del Dashboard
![Dashboard](assets/Dashboard_Mkt.png)

## 📚 Diccionario de Datos

A continuación se describen las principales tablas **dimensión (Dims)** y **hecho (Facts)** utilizadas en el modelo de datos.

---

### 🧱 Dimensiones (Dims)

#### 🧩 Dim_Customer
| Campo | Tipo de dato | Descripción |
|:------|:--------------|:-------------|
| `customer_key` | BIGINT | Clave sustituta (PK). |
| `customer_id` | BIGINT | Identificador original del cliente. |
| `first_name` | VARCHAR(80) | Nombre del cliente. |
| `last_name` | VARCHAR(80) | Apellido del cliente. |
| `email` | VARCHAR(120) | Correo electrónico del cliente. |
| `status` | VARCHAR(20) | Estado de la cuenta (activo/inactivo). |
| `created_at` | TIMESTAMP | Fecha de creación del registro. |

---

#### 🧩 Dim_Product
| Campo | Tipo de dato | Descripción |
|:------|:--------------|:-------------|
| `product_key` | BIGINT | Clave sustituta (PK). |
| `product_id` | BIGINT | Identificador original del producto. |
| `sku` | VARCHAR(50) | Código único del producto. |
| `product_name` | VARCHAR(100) | Nombre comercial del producto. |
| `category_id` | BIGINT | Identificador de la categoría. |
| `category_name` | VARCHAR(80) | Nombre de la categoría. |
| `list_price` | DECIMAL(12,2) | Precio de lista. |
| `status` | VARCHAR(20) | Estado del producto (activo/inactivo). |
| `created_at` | TIMESTAMP | Fecha de alta del producto. |

---

#### 🧩 Dim_Store
| Campo | Tipo de dato | Descripción |
|:------|:--------------|:-------------|
| `store_key` | BIGINT | Clave sustituta (PK). |
| `store_id` | BIGINT | Identificador original de la tienda. |
| `store_name` | VARCHAR(120) | Nombre de la tienda o sucursal. |

---

#### 🧩 Dim_Channel
| Campo | Tipo de dato | Descripción |
|:------|:--------------|:-------------|
| `channel_key` | BIGINT | Clave sustituta (PK). |
| `channel_id` | BIGINT | Identificador original del canal. |
| `channel_code` | VARCHAR(20) | Código abreviado del canal. |
| `channel_name` | VARCHAR(50) | Nombre descriptivo del canal (Online / Físico). |

---

#### 🧩 Dim_Address
| Campo | Tipo de dato | Descripción |
|:------|:--------------|:-------------|
| `address_key` | BIGINT | Clave sustituta (PK). |
| `address_id` | BIGINT | Identificador original de la dirección. |
| `line1` | VARCHAR(120) | Dirección principal o calle. |
| `city` | VARCHAR(80) | Ciudad asociada. |
| `province_name` | VARCHAR(80) | Provincia. |
| `postal_code` | VARCHAR(20) | Código postal. |
| `country_code` | CHAR(2) | Código ISO del país. |

---

#### 🧩 Dim_Time
| Campo | Tipo de dato | Descripción |
|:------|:--------------|:-------------|
| `time_key` | BIGINT | Clave sustituta (PK). |
| `date` | DATE | Fecha completa. |
| `date_key` | INT | Fecha en formato YYYYMMDD. |
| `year` | INT | Año. |
| `quarter` | INT | Trimestre del año. |
| `month` | INT | Mes numérico. |
| `month_name` | VARCHAR(15) | Nombre del mes. |
| `week` | INT | Semana del año. |
| `day` | INT | Día del mes. |
| `day_name` | VARCHAR(15) | Día de la semana. |
| `is_weekend` | BOOLEAN | Indicador de fin de semana. |

---

#### 🧩 Dim_Payment_Method
| Campo | Tipo de dato | Descripción |
|:------|:--------------|:-------------|
| `payment_key` | BIGINT | Clave sustituta (PK). |
| `method` | VARCHAR(50) | Método de pago (tarjeta, efectivo, transferencia, etc.). |
| `status` | VARCHAR(20) | Estado del pago (PAID, FAILED, REFUNDED). |

---

### 💾 Tablas de Hechos (Facts)

#### 💰 Fact_Order
| Campo | Tipo de dato | Descripción |
|:------|:--------------|:-------------|
| `order_id` | BIGINT | Identificador de la orden (PK). |
| `time_key` | BIGINT | FK hacia Dim_Time. |
| `customer_key` | BIGINT | FK hacia Dim_Customer. |
| `store_key` | BIGINT | FK hacia Dim_Store. |
| `channel_key` | BIGINT | FK hacia Dim_Channel. |
| `ship_address_key` | BIGINT | FK hacia Dim_Address (envío). |
| `bill_address_key` | BIGINT | FK hacia Dim_Address (facturación). |
| `subtotal` | DECIMAL(12,2) | Subtotal del pedido. |
| `shipping_fee` | DECIMAL(12,2) | Costo de envío. |
| `tax_amount` | DECIMAL(12,2) | Impuesto aplicado. |
| `total_amount` | DECIMAL(12,2) | Total de la orden. |

---

#### 📦 Fact_Order_Item
| Campo | Tipo de dato | Descripción |
|:------|:--------------|:-------------|
| `order_item_id` | BIGINT | Identificador del ítem (PK). |
| `order_id` | BIGINT | FK hacia Fact_Order. |
| `time_key` | BIGINT | FK hacia Dim_Time. |
| `customer_key` | BIGINT | FK hacia Dim_Customer. |
| `product_key` | BIGINT | FK hacia Dim_Product. |
| `store_key` | BIGINT | FK hacia Dim_Store. |
| `channel_key` | BIGINT | FK hacia Dim_Channel. |
| `quantity` | INT | Cantidad vendida. |
| `unit_price` | DECIMAL(12,2) | Precio unitario. |
| `discount_amount` | DECIMAL(12,2) | Monto de descuento. |
| `line_total` | DECIMAL(12,2) | Total por ítem. |

---

#### 💳 Fact_Payment
| Campo | Tipo de dato | Descripción |
|:------|:--------------|:-------------|
| `payment_id` | BIGINT | Identificador del pago (PK). |
| `order_id` | BIGINT | FK hacia Fact_Order. |
| `payment_key` | BIGINT | FK hacia Dim_Payment_Method. |
| `customer_key` | BIGINT | FK hacia Dim_Customer. |
| `time_key` | BIGINT | FK hacia Dim_Time. |
| `amount` | DECIMAL(12,2) | Monto del pago. |
| `paid_at` | TIMESTAMP | Fecha de pago. |
| `transaction_ref` | VARCHAR(100) | Código de transacción del sistema. |

---

#### 🚚 Fact_Shipment
| Campo | Tipo de dato | Descripción |
|:------|:--------------|:-------------|
| `shipment_id` | BIGINT | Identificador del envío (PK). |
| `order_id` | BIGINT | FK hacia Fact_Order. |
| `customer_key` | BIGINT | FK hacia Dim_Customer. |
| `time_key` | BIGINT | FK hacia Dim_Time. |
| `carrier` | VARCHAR(80) | Empresa transportista. |
| `shipped_at` | TIMESTAMP | Fecha de despacho. |
| `delivered_at` | TIMESTAMP | Fecha de entrega. |

---

#### 🌐 Fact_Web_Session
| Campo | Tipo de dato | Descripción |
|:------|:--------------|:-------------|
| `session_id` | BIGINT | Identificador de la sesión (PK). |
| `customer_key` | BIGINT | FK hacia Dim_Customer. |
| `started_time_key` | BIGINT | FK hacia Dim_Time (inicio). |
| `ended_time_key` | BIGINT | FK hacia Dim_Time (fin). |
| `channel_key` | BIGINT | FK hacia Dim_Channel. |
| `device` | VARCHAR(20) | Dispositivo utilizado (mobile/desktop). |
| `source` | VARCHAR(50) | Fuente de tráfico (email, ads, social, etc.). |
| `duration_seconds` | INT | Duración total de la sesión. |

---

#### 💬 Fact_NPS_Response
| Campo | Tipo de dato | Descripción |
|:------|:--------------|:-------------|
| `nps_id` | BIGINT | Identificador de la respuesta (PK). |
| `customer_key` | BIGINT | FK hacia Dim_Customer. |
| `channel_key` | BIGINT | FK hacia Dim_Channel. |
| `time_key` | BIGINT | FK hacia Dim_Time. |
| `score` | INT | Puntuación otorgada por el cliente (0–10). |
| `comment` | VARCHAR(255) | Comentario textual de la respuesta. |

---

## ✅ Conclusiones

La implementación del modelo dimensional permitió estructurar la información de EcoBottle de manera clara y orientada al análisis. La separación entre dimensiones y hechos asegura una base consistente, escalable y preparada para incorporar nuevos procesos comerciales (por ejemplo, devoluciones, campañas o inventario) sin necesidad de reestructurar el sistema completo.

Sin embargo, para la etapa analítica y la construcción del dashboard en Looker Studio, se priorizó el uso de una **One Big Table (OBT)**. Esta decisión permitió mejorar el rendimiento, evitar problemas de duplicación en métricas y garantizar filtros uniformes para todas las visualizaciones, optimizando la experiencia de análisis.

El dashboard desarrollado facilita el monitoreo de KPIs clave y habilita la toma de decisiones comerciales basadas en datos. Entre los principales hallazgos e insights observables:

- **Ventas por provincia** permite identificar mercados con mayor y menor desempeño, habilitando estrategias focalizadas por región.
- **Ranking mensual por producto** permite entender la dinámica de la demanda y evaluar decisiones de pricing, stock y campañas.
- **Usuarios activos y sesiones web** brindan visibilidad del comportamiento digital y su relación con la conversión a ventas.
- **NPS** ofrece una señal directa sobre la satisfacción de clientes y oportunidades de mejora en la experiencia.

En conclusión, el proyecto integra tanto una visión **técnica sólida** (modelado, ETL, estandarización de datos) como una **visión analítica orientada al negocio**, habilitando una plataforma confiable para el seguimiento del desempeño comercial y la toma de decisiones estratégicas en EcoBottle.

---

## 🛠️ Instrucciones de Ejecución Local

Sigue estos pasos para ejecutar el pipeline ETL y generar el Data Warehouse:

### 1) Fork del repositorio 

Primero realizar un fork del repositorio original:

https://github.com/AugustoCarmona/mkt_tp_final


Luego clonar tu fork:
```bash
git clone https://github.com/<tu-usuario>/<tu-repo>.git
cd <tu-repo>
```
Reemplazar <tu-usuario> por tu usuario de GitHub.

### 2) Crear y activar un entorno virtual

macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell)
```bash
python -m venv .venv
.\.venv\Scripts\activate
```

### 4) Instalar Dependencias

```bash
pip install -r requirements.txt
```

### 5) Ejecutar el Pipeline de Transformación

El archivo `main.py` orquesta toda la creación de Dimensiones, Hechos y la construcción final de la One Big Table utilizada en el dashboard.

```bash
python main.py
```

Si todo está correcto, deberías ver algo como:

```bash
→ Generando dimensiones...
→ Generando hechos...
→ Generando tabla OBT para Looker Studio...
→ Pipeline completada. Archivos listos en 'Data Warehouse/'
```

### 6) Ubicación de los Archivos Resultantes

Una vez finalizada la ejecución, los archivos quedan disponibles en:

```
Data Warehouse/
├── dim_*.csv
├── fact_*.csv
└── one_big_table.csv  
```

---

## 🧾 Créditos

Este proyecto fue desarrollado por **Juan Ignacio Castillo** como trabajo práctico final de la materia **Introducción al Marketing Online y los Negocios Digitales.**
Se utilizó como punto de partida la base de datos y estructura provistas por la cátedra.
El diseño del **modelo dimensional**, la **implementación del proceso ETL**, la **desnormalización a One Big Table** y la **construcción del dashboard en Looker Studio** fueron realizados de manera individual.
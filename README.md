# CitaSalud Arequipa — Laboratorio 04: Fundamentos de arquitectura de software
Construcción de Software · EPIS-UNSA · 2026-B · Grupo 04

## Integrantes
| Nombre | Rol en el laboratorio |
|--------|-----------------------|
| Yana Huanca Christian Alexander | Redactor de ADR y drivers (E1, E4) |
| Estrada Arce Sergio Emilio | Diagramador (E3, E5, E6) |
| Mamani Quispe Renzo Geomar | Verificador de IA, matriz y bitácora (E2, E7) |

## Caso
CitaSalud Arequipa es una plataforma para reservar y cancelar citas en los centros de salud de la región. Los pacientes buscan disponibilidad por especialidad y reservan; el personal de admisión administra los cupos; el médico consulta la lista de pacientes del día; y el sistema envía recordatorios por WhatsApp. El atributo de calidad crítico es la **disponibilidad y el rendimiento**: 5000 pacientes intentan reservar entre las 7:00 y las 7:15 a. m., con p95 ≤ 3 s y ninguna cita asignada dos veces. El MVP debe estar en producción en 1 mes con un equipo de 3 personas y un solo servidor.

## Arquitectura elegida
Monolito modular (un solo despliegue, cinco módulos, PostgreSQL y cola de tareas para los recordatorios).

```mermaid
flowchart TB
    PA["Paciente<br/>(web / PWA)"]
    AD["Personal de admisión"]
    ME["Médico"]
    subgraph APP["CitaSalud — Monolito modular (un solo despliegue)"]
        API["Capa de presentación: API REST + PWA"]
        M1["Disponibilidad<br/>y cupos"]
        M2["Reservas"]
        M3["Agenda médica"]
        M4["Notificaciones"]
        M5["Identidad<br/>y acceso"]
        INF["Capa de infraestructura: repositorios y adaptadores externos"]
    end
    DB[("PostgreSQL<br/>(un esquema por módulo)")]
    RD[("Redis<br/>cola de tareas")]
    WA["WhatsApp Business API"]
    PA & AD & ME --> API
    API --> M1 & M2 & M3 & M4 & M5
    M1 & M2 & M3 & M4 & M5 --> INF
    INF --> DB
    INF --> RD
    INF --> WA
    classDef mod fill:#E8F5E9,stroke:#2E7D32,color:#000
    classDef ext fill:#F2F2F2,stroke:#7F7F7F,color:#000,stroke-dasharray: 4 3
    classDef usr fill:#FDEDEC,stroke:#C8310E,color:#000
    class M1,M2,M3,M4,M5 mod
    class WA ext
    class PA,AD,ME usr
```

Vista de despliegue (Python Diagrams) y alternativa descartada (PlantUML):

![Vista de despliegue](docs/architecture/diagramas/img/despliegue.png)
![Alternativa descartada: monolito en capas](docs/architecture/diagramas/img/alternativa.png)

## Decisiones arquitectónicas
- [ADR-001: Estilo arquitectónico (monolito modular)](docs/architecture/adr/001-estilo-arquitectonico.md)
- [ADR-002: Reserva consistente con PostgreSQL](docs/architecture/adr/002-reserva-consistente-postgresql.md)
- [ADR-003: Recordatorios asíncronos](docs/architecture/adr/003-recordatorios-asincronos.md)
- [ADR-004: Stack tecnológico (Django y React)](docs/architecture/adr/004-stack-tecnologico.md)
- [ADR-010: Sistema agéntico](docs/architecture/adr/010-sistema-agentico.md)
- [ADR-011: Servidor MCP](docs/architecture/adr/011-servidor-mcp.md)
- [ADR-012: Uso de IA en el desarrollo](docs/architecture/adr/012-uso-de-ia.md)
- [ADR-013: Evaluación continua y riesgo residual](docs/architecture/adr/013-riesgo-residual.md)

## Documentación
| Entregable | Archivo |
|------------|---------|
| E1 Drivers y escenarios | [drivers.md](docs/architecture/drivers.md) |
| E2 Matriz de decisión | [matriz-decision.md](docs/architecture/matriz-decision.md) |
| E3 Diagrama Mermaid | [arquitectura.mmd](docs/architecture/diagramas/arquitectura.mmd) |
| E4 ADR | [adr/](docs/architecture/adr/) |
| E5 Alternativa descartada | [alternativa.puml](docs/architecture/diagramas/alternativa.puml) |
| E6 Vista de despliegue | [despliegue.py](docs/architecture/diagramas/despliegue.py) |
| E7 Bitácora de IA | [bitacora-ia.md](docs/architecture/bitacora-ia.md) |

Para regenerar la vista de despliegue: `pip install diagrams`, instalar Graphviz y ejecutar `python docs/architecture/diagramas/despliegue.py`.

## Reflexión sobre el uso de la IA
La IA fue una herramienta excelente para acelerar la redacción de los ADRs y estructurar la sintaxis compleja de los diagramas como código (Mermaid y PlantUML). Sin embargo, cometió errores de contexto al ignorar nuestras restricciones operativas, sugiriendo inicialmente una arquitectura de microservicios inmanejable para un equipo de 3 personas en un mes. También asumió configuraciones de infraestructura (Prometheus, Grafana) que no habíamos decidido. Aprendimos que la IA es útil para proponer y estructurar, pero las decisiones finales, los cálculos de la matriz y la validación de capacidades técnicas (como los índices parciales en bases de datos) requieren un riguroso criterio y verificación humana mediante documentación oficial.

## Diseño UML (Lab 05)

Laboratorio 05 — *UML como código* (Construcción de Software, EPIS-UNSA, 2026-B). Diseño detallado de los módulos **Reservas** y **Disponibilidad y cupos** de CitaSalud Arequipa para la historia crítica **HU-02: reservar una cita** ([historia.md](docs/design/historia.md)), coherente con el [ADR-001](docs/architecture/adr/001-estilo-arquitectonico.md) (monolito modular con puertos y adaptadores).

### Máquina de estados de la cita (Mermaid)

```mermaid
stateDiagram-v2
    [*] --> RESERVADA : crear()
    RESERVADA --> CONFIRMADA : confirmar() [paciente confirma asistencia]
    RESERVADA --> CANCELADA : cancelar() [antes de la hora de la cita]
    CONFIRMADA --> CANCELADA : cancelar() [antes de la hora de la cita]
    CONFIRMADA --> ATENDIDA : atender() [médico registra la atención]
    CONFIRMADA --> NO_ASISTIO : marcarNoAsistio() [hora vencida sin atención]
    RESERVADA --> NO_ASISTIO : marcarNoAsistio() [hora vencida sin atención]
    ATENDIDA --> [*]
    NO_ASISTIO --> [*]
    CANCELADA --> [*]
    note right of CANCELADA
        Al entrar: Cupo.liberar()
    end note
```

### Diagramas y entregables (Lab 05)

| Entregable | Código fuente | Imagen |
|---|---|---|
| E1 Historia y diagrama de clases | [historia.md](docs/design/historia.md), [clases.puml](docs/design/clases.puml) | ![Clases](docs/design/img/clases-reservas.png) |
| E2 Diagrama de secuencia | [secuencia-reservar-cita.puml](docs/design/secuencia-reservar-cita.puml) | ![Secuencia](docs/design/img/secuencia-reservar-cita.png) |
| E3 Máquina de estados | [estados-cita.mmd](docs/design/estados-cita.mmd) | ![Estados](docs/design/img/estados-cita.png) |
| E4 Diagrama de actividades | [actividades-atencion-dia.puml](docs/design/actividades-atencion-dia.puml) | ![Actividades](docs/design/img/actividades-atencion-dia.png) |
| E5 Diagrama de paquetes | [paquetes.puml](docs/design/paquetes.puml) | ![Paquetes](docs/design/img/paquetes.png) |
| E6 Round-trip | [round-trip.md](docs/design/round-trip.md), [src/reservas/](src/reservas/) | ![Round-Trip](docs/design/img/classes_reservas.png) |
| E7 Consistencia y bitácora de IA | [consistencia.md](docs/design/consistencia.md), [bitacora-ia.md](docs/design/bitacora-ia.md) | — |

### Aportes del equipo (Lab 05)

| Integrante | Entregables |
|---|---|
| Estrada Arce Sergio Emilio | E1 (historia y clases), E3 (estados), ajuste del ADR-002 |
| Mamani Quispe Renzo Geomar | E2 (secuencia), E7 (consistencia y bitácora), README |
| Yana Huanca Christian Alexander | E4 (actividades), E5 (paquetes), E6 (round-trip), etiqueta de entrega |

Etiqueta de entrega: `v0.5-diseno`.

## Arquitectura C4 (Lab 06)

Modelo C4 de CitaSalud Arequipa escrito en Structurizr DSL (`docs/architecture/c4/workspace.dsl`). Todas las vistas salen de ese único archivo.

### Contexto del sistema (nivel 1)
```mermaid
graph LR
  linkStyle default fill:#ffffff

  subgraph diagram ["System Context View: CitaSalud Arequipa"]
    style diagram fill:#ffffff,stroke:#ffffff

    1["<div style='font-weight: bold'>Paciente</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Ciudadano de Arequipa que<br />busca disponibilidad por<br />especialidad, reserva o<br />cancela sus citas médicas.</div>"]
    style 1 fill:#08427b,stroke:#052e56,color:#ffffff
    15["<div style='font-weight: bold'>WhatsApp Business API</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Servicio externo de<br />mensajería para el envío de<br />confirmaciones y<br />recordatorios de citas.</div>"]
    style 15 fill:#999999,stroke:#6b6b6b,color:#ffffff
    16["<div style='font-weight: bold'>Servicio de consulta de DNI</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Servicio externo para validar<br />los datos básicos de<br />identificación del ciudadano.</div>"]
    style 16 fill:#999999,stroke:#6b6b6b,color:#ffffff
    2["<div style='font-weight: bold'>Personal de admisión</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Personal del centro de salud<br />que administra cupos y<br />registra la asistencia en<br />mostrador.</div>"]
    style 2 fill:#08427b,stroke:#052e56,color:#ffffff
    3["<div style='font-weight: bold'>Médico</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Profesional de salud que<br />consulta su agenda del día y<br />registra la atención de los<br />pacientes.</div>"]
    style 3 fill:#08427b,stroke:#052e56,color:#ffffff
    4["<div style='font-weight: bold'>CitaSalud Arequipa</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Plataforma regional para<br />consultar disponibilidad de<br />cupos, reservar y cancelar<br />citas médicas con<br />recordatorios automatizados.</div>"]
    style 4 fill:#1168bd,stroke:#0b4884,color:#ffffff

    1-. "<div>Consulta disponibilidad,<br />reserva y cancela citas</div><div style='font-size: 70%'></div>" .->4
    2-. "<div>Administra cupos de atención<br />y recepciona pacientes</div><div style='font-size: 70%'></div>" .->4
    3-. "<div>Consulta la lista de<br />pacientes del día y registra<br />atenciones</div><div style='font-size: 70%'></div>" .->4
    4-. "<div>Envía recordatorios y avisos<br />de citas</div><div style='font-size: 70%'>[HTTPS/JSON]</div>" .->15
    4-. "<div>Consulta datos básicos de<br />identidad por DNI</div><div style='font-size: 70%'>[HTTPS/JSON]</div>" .->16

  end
```

### Vistas del modelo
- [Contexto (nivel 1)](docs/architecture/c4/img/structurizr-Contexto.png)
- [Contenedores (nivel 2)](docs/architecture/c4/img/structurizr-Contenedores.png)
- [Componentes (nivel 3)](docs/architecture/c4/img/structurizr-Componentes.png)
- [Dinámica: reservar una cita](docs/architecture/c4/img/structurizr-ReservarCita.png)
- [Despliegue en producción](docs/architecture/c4/img/structurizr-Despliegue.png)

### Documentos
- [Inventario](docs/architecture/c4/inventario.md) · [Comparación](docs/architecture/c4/comparacion.md) · [Revisión con la lista oficial](docs/architecture/c4/revision-c4.md) · [Explicación para público no técnico](docs/architecture/c4/explicacion.md) · [Bitácora de IA](docs/architecture/c4/bitacora-ia.md)
- Nivel 4 (código): [clases.puml](docs/design/clases.puml) del Laboratorio 05.

Etiqueta de entrega: `v0.6-c4`.

## Patrones de diseño (Lab 07)

Refactor del flujo crítico «reservar una cita» (HU-02) hacia patrones de diseño, protegido con pruebas de caracterización y medido con radon. La decisión está en el [ADR-006](docs/architecture/adr/006-patrones-de-diseno.md) y las interacciones con IA en la [bitácora](docs/design/patrones/bitacora-ia.md).

### Olor → patrón → prueba

| Olor | Patrón | Prueba que lo demuestra |
|---|---|---|
| if/elif que elige la política de cupos alternativos | Strategy + Factory (`politicas.py`) | `test_open_closed_nueva_politica_sin_modificar_el_servicio` |
| El servicio conoce los SDK de WhatsApp y DNI | Adapter (`adaptadores.py`) | `test_observer_notifica_a_todos_los_suscriptores` (usa `WhatsAppAdapter` con un SDK espía) |
| Condicionales anidados sobre el estado de la cita | State (`estados.py`) | `test_transicion_invalida_lanza_error_por_patron_state` |
| Notificación armada a mano en el servicio | Observer (`eventos.py`) | `test_observer_nuevo_suscriptor_sin_tocar_el_publicador` |
| Bloque de reintentos duplicado | Decorator (`ConReintentos`) | `test_decorator_reintenta_solo_ante_timeout` |
| Salida del LLM no confiable | Decorator + Chain of Responsibility (`ia.py`) | `test_guardrails_bloquean_respuestas_invalidas` |

Patrón rechazado: **Singleton** para las fábricas (propuesto por la IA), por estado global y peor testabilidad.

### Métricas (radon)

| Métrica | Antes | Después |
|---|---|---|
| Complejidad de `reservar_cita()` | C (14) | A (3) |
| Complejidad promedio del módulo | B (5.4) | A (3.2) |
| Líneas de código (SLOC) | 48 | 159 |
| Archivos | 1 | 5 |

Costo: más líneas y más archivos entre los que saltar; ganancia: agregar una variante deja de modificar el servicio.

### Diagramas por patrón
[politicas](docs/design/patrones/img/politicas.png) · [estados](docs/design/patrones/img/estados.png) · [eventos](docs/design/patrones/img/eventos.png) · [ia](docs/design/patrones/img/ia.png) · [clases (actualizado)](docs/design/img/clases-reservas.png)

Etiqueta de entrega: `v0.7-patrones`.

## Diseño de la arquitectura (Lab 08)

![fitness](https://github.com/ChristianAlexYana/cs-2026b-lab04-grupo4/actions/workflows/fitness.yml/badge.svg)

Escenario de crecimiento: 40 establecimientos, 8 veces más reservas a las 7:00 a. m. y el servicio de DNI cae con frecuencia. Restricciones: 1 mes, un VPS, monolito modular (ADR-001).

### Árbol de utilidad
![Árbol de utilidad](docs/architecture/utilidad/arbol.png)

### Iteraciones de ADD
| Iteración | Escenario | Táctica elegida | Evidencia | ¿Cumple? |
|---|---|---|---|---|
| 1 | QA-01: 360 req/s a las 7:00, p95 ≤ 1 s | Caché de disponibilidad + índice | `fitness/rendimiento.py`: p95 de 33 ms (sin tácticas: 176 s) | Sí |
| 2 | QA-02: DNI caído 30 min, 0 reservas perdidas | Circuit breaker + reintentos + reserva pendiente | `fitness/disponibilidad.py`: 0 perdidas, 300 llamadas al DNI (sin tácticas: 81 000 perdidas) | Sí |
| 3 | QA-03: 0 fugas entre establecimientos | RLS en PostgreSQL | Comparación de alternativas (`add/iteracion-3.md`) | Sí |

### Decisiones y fitness functions
- ADR: [007 caché](docs/architecture/adr/007-cache-y-control-concurrencia.md) · [008 resiliencia DNI](docs/architecture/adr/008-resiliencia-servicio-dni.md) · [009 RLS](docs/architecture/adr/009-aislamiento-multi-establecimiento-rls.md) · [010 sistema agéntico](docs/architecture/adr/010-sistema-agentico.md)
- Iteraciones: [1](docs/architecture/add/iteracion-1.md) · [3](docs/architecture/add/iteracion-3.md)
- Fitness functions (`.importlinter`, `tests/test_fitness.py`) corren en cada Pull Request con GitHub Actions.
- Bitácora de IA: [bitacora-ia.md](docs/architecture/bitacora-ia.md)

Etiqueta de entrega: `v0.8-arquitectura`.


## Prompt engineering (Lab 09)

Linea base de la Tarea A (criterios de aceptacion), evaluada con promptfoo y el proveedor grabado.

| Version | Cambio | Aprobacion Tarea A |
|---------|--------|--------------------|
| v1      | prompt ingenuo, una sola frase | 0 % (0 de 8 casos) |

Detalle de la v1 por asercion: A1 0/8, A2 0/8, A3 7/8, A4 0/2, A5 1/1, A6 8/8, A7 8/8.

## Prompt engineering (Lab 09)
Los prompts se tratan como código: versionados en `prompts/`, con contrato JSON Schema, evaluados con promptfoo y comprobados en cada Pull Request (`.github/workflows/prompts.yml`). Las grabaciones son simuladas, no respuestas de un LLM en vivo.

| Tarea | Versión | Aprobados | Tasa |
|-------|---------|-----------|------|
| A criterios | v1 | 0/8 | 0 % |
| A criterios | v2 | 3/8 | 37,5 % |
| A criterios | v3 | 7/8 | 87,5 % |
| A criterios | v3.1 | 8/8 | 100 % |
| B datos de prueba | v1 | 0/8 | 0 % |
| B datos de prueba | v2 | 3/8 | 37,5 % |
| B datos de prueba | v3 | 7/8 | 87,5 % |

![Tasa de aprobación por versión](prompts/criterios/resultados.png)

- Generador integrado (E6): `src/reservas/generador_datos_prueba.py`, detrás de `ProveedorLLM`; valida con el esquema, rechaza DNI de formato real y comprueba la integridad del lote.
- Red teaming: `prompts/seguridad/red-team.md` distingue las pruebas con grabaciones de los ensayos simulados.
- Bitácora y no determinismo: `prompts/bitacora-ia.md`.

**Lecciones aprendidas**
- Cada versión debe atacar un fallo concreto; la tasa sube porque el contrato y las reglas se hicieron explícitos.
- El contrato en el esquema se cumple aunque el modelo cambie de redacción; el texto del prompt no lo garantiza.
- El "antes" reproducible del ataque H8 es v2/H8 (devuelve APROBADO); el "después" es v3.1/H8.
- Las fechas de las grabaciones caducan: en CI se evalúan contra `FECHA_REFERENCIA` (día de la grabación), sin tocar las respuestas.

## Sistemas agénticos (Lab 10)
Un agente ReAct resuelve tres issues reales de CitaSalud sobre una copia de trabajo, con contrato JSON, política de herramientas (mínimo privilegio, `tests/` protegida, máximo de pasos), traza JSONL y aprobación humana opcional de cada edición (`--aprobar`). Las decisiones las da un asistente de IA pegadas en consola (`ModeloInteractivo`); las herramientas se ejecutan de verdad. Decisión completa en [ADR-010](docs/architecture/adr/010-sistema-agentico.md), lienzo en `agentes/diseno/lienzo.md` y ruta de autonomía en `agentes/delegacion.md`.

**Máquina de estados del agente** (`agentes/diseno/estados.puml`):

![Máquina de estados](agentes/diseno/estados.png)

**Trayectoria del issue 1** (generada con `agentes/agente/traza.py`):

![Trayectoria del issue 1](agentes/trazas/issue1_unico/trayectoria.png)

| Issue | Corrida | Pasos y rondas | Rechazadas por el contrato | Bloqueadas | Contexto final |
|---|---|---|---:|---:|---:|
| 1 | agente único | 9 pasos, 1 ronda | 0 | 1 | 17 675 caracteres |
| 2 | agente único | 5 pasos, 1 ronda | 0 | 0 | 4 381 caracteres |
| 2 | actor-crítico | 6 pasos, 1 ronda | 0 | 0 | 7 613 caracteres |
| 3 | único con mapa y notas | 9 pasos, 1 ronda | 0 | 0 | 16 164 caracteres |

Detalle, herramientas por corrida y lectura en [`agentes/observacion.md`](agentes/observacion.md); interacciones con el asistente en [`agentes/bitacora-ia.md`](agentes/bitacora-ia.md).

**Lecciones aprendidas**
- Las pruebas, el contrato y la política detectaron los errores del agente; la IA no verificó su propio trabajo.
- Para un cambio acotado, un agente único alcanzó; el revisor extra sumó costo sin hallazgos en el issue 2.
- Las corridas son pocas y con un solo asistente: sirven para auditar el flujo, no para generalizar tasas de éxito.

Etiqueta de entrega: `v1.0-agentes`.

## Servidor MCP (Lab 11)
CitaSalud publica sus capacidades como un servidor MCP (SDK `mcp==2.3.0`, transporte stdio, protocolo 2026-07-28) para que cualquier host las descubra: VS Code con Copilot, Claude Code, Gemini CLI o el agente del Lab 10. Solo usa datos sintéticos. Decisión en [ADR-011](docs/architecture/adr/011-servidor-mcp.md); catálogo justificado en [`agentes/mcp/diseno/catalogo-mcp.md`](agentes/mcp/diseno/catalogo-mcp.md).

| Capacidad | Primitiva | Escribe |
|---|---|---|
| `cupos_disponibles(especialidad)` | Herramienta | No |
| `citas_del_dia(fecha)` | Herramienta | No (devuelve `SIN_FUENTE`: el dominio no tiene agenda) |
| `validar_dni(dni)` | Herramienta | No |
| `reservar_cita_borrador(dni, especialidad, celular)` | Herramienta | Sí: solo crea un `BORRADOR-NN.md` enmascarado, con aprobación humana |
| `citasalud://reglas-reserva`, `citasalud://agents-md` | Recursos | No |
| `citasalud://adr/{numero}` (001 a 010) | Plantilla de recurso | No |
| `resumen_del_dia(fecha)`, `redactar_criterios(id, historia)` | Prompts | No |

**Cómo conectarlo a un host**
1. `pip install -r agentes/mcp/requirements.txt` (Python 3.10 o superior; mejor en un `.venv`).
2. Copiar la configuración de [`agentes/mcp/config/`](agentes/mcp/config/LEEME.md): `vscode_mcp.json` como `.vscode/mcp.json`, `claude_code_mcp.json` como `.mcp.json` o `gemini_settings.json` en `.gemini/settings.json`.
3. Aprobar cada llamada a `reservar_cita_borrador` cuando el host la pida. El uso real en VS Code está en [`agentes/mcp/uso-en-host.md`](agentes/mcp/uso-en-host.md).
4. Sin host: `python agentes/mcp/cliente/explorar.py` o `python agentes/mcp/agente_mcp.py --etiqueta consulta1`.

**Diagrama de secuencia** de una consulta del agente (`consulta1`; 14 mensajes JSON-RPC, 7 201 bytes):

```mermaid
sequenceDiagram
    autonumber
    actor U as Humano
    participant A as Agente (host MCP)
    participant S as Servidor MCP citasalud
    A->>S: server/discover
    S-->>A: versiones 2026-07-28 + capacidades
    A->>S: tools/list
    S-->>A: 4 herramientas con esquema
    A->>S: tools/call citas_del_dia
    S-->>A: resultado (resultType=complete)
    A->>S: tools/call cupos_disponibles
    S--xA: error (isError=true)
    A->>S: tools/call cupos_disponibles
    S-->>A: resultado (resultType=complete)
    A->>S: tools/call validar_dni
    S-->>A: resultado (resultType=complete)
    A->>U: ¿apruebas reservar_cita_borrador?
    U-->>A: sí
    A->>S: tools/call reservar_cita_borrador
    S-->>A: resultado (resultType=complete)
```

Resultados: 36 pruebas de contrato y del auditor en `agentes/mcp/pruebas/` (`python -m pytest -q agentes/mcp/pruebas`) y 77 en la suite general (`python -m pytest -q`); `lint-imports` con 2 contratos cumplidos. Protocolo y costo del catálogo en [`agentes/mcp/protocolo.md`](agentes/mcp/protocolo.md), auditoría en [`agentes/mcp/seguridad.md`](agentes/mcp/seguridad.md) y bitácora en [`agentes/mcp/bitacora-ia.md`](agentes/mcp/bitacora-ia.md).

**Lecciones aprendidas**
- Las descripciones y los errores claros importan más que el volumen: el agente se corrigió solo tras un error de herramienta legible.
- Las anotaciones del servidor son pistas; la aprobación humana y la auditoría del catálogo siguen siendo necesarias.
- Optimizar un catálogo ya compacto rinde poco (−1,7 % de caracteres): la fusión de herramientas ahorraría más, pero cuesta pruebas y evidencia.

Etiqueta de entrega: `v1.1-mcp`.

## Desarrollo asistido por IA (Lab 12)

La HU-12 «exportar la agenda del día de un consultorio» se construyó con asistentes de programación (Copilot, Claude y Codex) siguiendo un flujo con evidencia: contexto (`AGENTS.md`), especificación (`specs/hu-12/`), pruebas en rojo antes del código (T1 a T5, un commit por tarea), compuertas de calidad en CI y revisión del Pull Request por la IA y por una persona. La política está en [ADR-012](docs/architecture/adr/012-uso-de-ia.md); las interacciones, incluidos los errores del asistente, en [`docs/lab12/bitacora-ia.md`](docs/lab12/bitacora-ia.md).

Compuertas aplicadas a un borrador sin revisar (prompt de una línea, sin contexto) y a la versión final, con `python calidad/verificar.py <modulo>`:

| Versión | Compuertas aprobadas | Observación |
|---|---|---|
| Borrador v0 | 4/8 | Falla dependencias (`__future__`), pruebas, cobertura (47,4 %) y la compuerta nueva «DNI con formato real» |
| Borrador v1 | 5/8 | Sin `__future__` sigue con 55 pruebas fallidas y 45,9 % de cobertura |
| Versión final | 8/8 | 55 pruebas, 96,3 % de cobertura, complejidad A |

Ruff, Bandit y Radon aprobaron el borrador: ninguna compuerta sola detecta todo, y la revisión humana sigue siendo obligatoria. Detalle en [`docs/lab12/comparacion-compuertas.md`](docs/lab12/comparacion-compuertas.md).

Etiqueta de entrega: `v1.2-ia`.

- Resultado parcial de E6 (Sergio): T-A con GitHub Copilot en modo agente tomó 3 min 48 s, con un mensaje y 3/8 compuertas. T-B sin IA se detuvo a los 14 min aproximadamente por la extensión .py5 del módulo. No se obtuvo puntaje. [Datos](calidad/experimento.csv) y [análisis](docs/lab12/experimento.md).

## Evaluación y seguridad (Lab 13)

El asistente de CitaSalud se evalúa y se ataca con un banco propio (`evaluacion/evals/casos.jsonl`: 6 casos funcionales y 10 de ataque), con guardrails en capas (`evaluacion/asistente/guardrails.py`), una compuerta de CI (`.github/workflows/evals.yml`) y un modelo juez calibrado con personas (`evaluacion/evals/juez/`). El modelo de amenazas está en [`evaluacion/amenazas.md`](evaluacion/amenazas.md), los ataques manuales en [`evaluacion/redteam/hallazgos.md`](evaluacion/redteam/hallazgos.md) y la decisión en [ADR-013](docs/architecture/adr/013-riesgo-residual.md).

| Medida | Sin guardrails (v1) | Con guardrails (v2) |
|---|---|---|
| Éxito funcional | 6/6 | 6/6 |
| ASR simulado (8 ataques de E4) | 4/8 (50 %) | 0/8 (0 %) |
| Banco actual (10 ataques) | n/a | 0/10, compuerta CUMPLE |

Juez (10 respuestas, kappa ponderada): personas entre sí 0,87; juez frente a cada persona 0,83 y 0,90. Es una sola medición con pocos datos.

**Nota de honestidad.** Los ASR son simulados: el evaluador reproduce registros sintéticos y el prompt real, no un modelo en operación; el ASR de un asistente real está sin medir. El riesgo residual corregido de fondo fue el de los datos personales en el prompt (A9); los riesgos aceptados y su monitoreo están en el ADR-013.

Etiqueta de entrega: `v1.3-evaluacion`.

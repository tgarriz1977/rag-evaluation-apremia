# Inventario de citas de jurisprudencia — sentencias de apremio (EXP-005)

Extraido de 51 sentencias (34 substantivas + 17 monitoria) en `/home/llaza/ARBA/Rag/rag-evaluation/datasets/evaluacion-inicial/docs`.
Hibrido: regex determinista (precision) + pase de completitud LLM (recall por-nombre + propositions).

- **Fallos distintos: 275** (CSJN+SCBA con id + por-nombre)
  - con id formal (Fallos T:P / causa-ID): 112
  - solo por nombre (sin id en el corpus): 163
- Acordadas reglamentarias (RUTEADAS FUERA del corpus): 4

## Top fallos por frecuencia (nº de archivos que lo citan)

| # | Cita | Tribunal | Frec | Fuente | Proposición (holding) |
|--|--|--|:--:|:--:|--|
| 1 | **Fallos 326:3899** | CSJN | 12 | llm+regex | La prescripción de las obligaciones tributarias se rige por el Código Civil (legislación d |
| 2 | **Ac. 90.299** | SCBA | 9 | llm+regex | La ejecucion fiscal no admite discusion del procedimiento administrativo antecedente ni de |
| 3 | **Ac. 51.472** | SCBA | 6 | llm+regex | La SCBA flexibiliza el rigor del apremio cuando se trasunta de forma manifiesta la inexist |
| 4 | **C. 121.754** | SCBA | 6 | llm+regex | Jurisprudencia invocada por la demandada en apoyo de la inconstitucionalidad de los arts.  |
| 5 | **C. 81.253** | SCBA | 6 | llm+regex | La SCBA adopta la doctrina Filcrosa: la regulacion de la prescripcion de las obligaciones  |
| 6 | **Ac. 72.785** | SCBA | 5 | llm+regex | La excepcion de inhabilidad de titulo solo procede sobre las formas extrinsecas del titulo |
| 7 | **Ac. 79.847** | SCBA | 5 | llm+regex | La excepción de inhabilidad de título procede cuando se desconoce la existencia de la deud |
| 8 | **Fallos 332:616** | CSJN | 5 | llm+regex | Confirma la línea Filcrosa: las provincias carecen de competencia para apartarse de los pl |
| 9 | **Fallos 342:1903** | CSJN | 5 | llm+regex | Precedente de la CSJN que ratifica que la legislacion de fondo (Codigo Penal/Civil) rige l |
| 10 | **A. 71.078** | SCBA | 4 | llm+regex | Leading case: la SCBA declaró la inconstitucionalidad de los arts. 18 y 21 del Código Fisc |
| 11 | **A. 72.776** | SCBA | 4 | llm+regex | La SCBA declaro la inconstitucionalidad e inaplicabilidad de los arts. 21 y 24 del CF en m |
| 12 | **Fallos 317:1400** | CSJN | 4 | llm+regex | Se flexibiliza el rigor de la ejecucion fiscal cuando se trasunta de forma manifiesta la i |
| 13 | **Fallos 318:1151** | CSJN | 4 | llm+regex | No puede exagerarse el formalismo hasta admitir una condena por deuda inexistente cuando t |
| 14 | **Ac. 34.218** | SCBA | 3 | llm+regex | El apremio es proceso sumarisimo; la restriccion sobre el origen del credito se funda en l |
| 15 | **Ac. 78.644** | SCBA | 3 | llm+regex | Corresponde al ejecutado la carga de la prueba de los hechos en que funde las excepciones. |
| 16 | **C. 102.888** | SCBA | 3 | llm+regex | La prohibicion de declarar oficiosamente la prescripcion alcanza a las causales de interru |
| 17 | **C. 99.094** | SCBA | 3 | llm+regex | La doctrina sobre la potestad nacional de regular las obligaciones alcanza a todo lo relat |
| 18 | **Fallos 278:346** | CSJN | 3 | llm+regex | El examen del título ejecutivo cede cuando de los autos surge la inexistencia de la deuda, |
| 19 | **L. 89.667** | SCBA | 3 | llm+regex | La prohibicion de declarar oficiosamente la prescripcion rige tambien para las circunstanc |
| 20 | **A. 69.340** | SCBA | 2 | llm+regex | Por mayoria, la SCBA sigue el mismo criterio (Filcrosa) sobre la competencia nacional en m |
| 21 | **A. 71.388** | SCBA | 2 | llm+regex | Marca el inicio de un debate en la SCBA con visiones divergentes sobre la prescripcion tra |
| 22 | **A. 72.823** | SCBA | 2 | llm+regex | El principio de realidad económica se vulnera cuando, por exigencias formales, se contradi |
| 23 | **Ac. 49.561** | SCBA | 2 | llm+regex | La excepcion de inhabilidad de titulo solo procede sobre las formas extrinsecas del titulo |
| 24 | **Ac. 52.544** | SCBA | 2 | llm+regex | La restriccion cognoscitiva del apremio se funda en la presuncion de legitimidad del titul |
| 25 | **Ac. 79.302** | SCBA | 2 | llm+regex | El ejecutado puede articular los reproches sobre el origen del crédito en un juicio ordina |
| 26 | **C. 100.498** | SCBA | 2 | llm+regex | Los actos suspensivos del curso de la prescripción deben ser invocados y probados por el i |
| 27 | **C. 108.497** | SCBA | 2 | llm+regex | La causal interruptiva, suspensiva o de dispensa no articulada oportunamente no resulta at |
| 28 | **CCAMP, C-3610-DO1, “Ortiz”** | Camara | 2 | llm | Sintetiza la doctrina sobre la carga de invocar y probar los actos interruptivos, suspensi |
| 29 | **CSJN, F. 1133. XLI, “Fisco Nacional c/ Transportes 9 de Julio S.A.” (0** | CSJN | 2 | llm | No puede exagerarse el formalismo hasta admitir una condena por deuda inexistente cuando e |
| 30 | **Fallos 198:139** | CSJN | 2 | llm+regex | Precedente de la CSJN que integra la linea doctrinaria sobre extincion de acciones y penas |
| 31 | **Fallos 298:626** | CSJN | 2 | llm+regex | El análisis del título ejecutivo cede ante la inexistencia de deuda o falta de legitimació |
| 32 | **Fallos 302:861** | CSJN | 2 | llm+regex | Sostiene la excepción al examen meramente extrínseco del título ejecutivo (deuda inexisten |
| 33 | **Fallos 303:909** | CSJN | 2 | llm+regex | Sobre los mecanismos de pago provisorio de impuestos vencidos / liquidación express previo |
| 34 | **Fallos 332:2108** | CSJN | 2 | llm | Reitera los fundamentos de Filcrosa sobre la competencia nacional para regular la prescrip |
| 35 | **Fallos 332:2250** | CSJN | 2 | llm+regex | Reitera los fundamentos de Filcrosa sobre la prescripcion de obligaciones tributarias loca |
| 36 | **L. 95.260** | SCBA | 2 | llm+regex | La interrupción, suspensión o dispensa de la prescripción solo pueden ponderarse si el int |
| 37 | **"Fisco PBA c/ Buisart, Alicia Beatriz s/ Apremio" (conf. CCASN 2011)** | Camara | 1 | llm | El momento de la toma de posesion marca la situacion de las partes respecto de las obligac |
| 38 | **A. 71.538** | SCBA | 1 | llm+regex | El art. 133/159 CF establece un dies a quo ajeno a la norma de fondo y resulta inconstituc |
| 39 | **A. 71.973** | SCBA | 1 | llm+regex | La unidad de la jurisprudencia bonaerense no menoscaba el deber de los jueces de fallar se |
| 40 | **A. 72.295** | SCBA | 1 | llm+regex | El art. 21 CF (t.o. 2011) viola el debido proceso al estructurar la responsabilidad solida |

## Fallos citados SOLO por nombre (necesitan resolucion nombre→id para sourcing)

- **CCAMP, C-3610-DO1, “Ortiz”** (Camara, 2 arch.) — Sintetiza la doctrina sobre la carga de invocar y probar los actos interruptivos, suspensivos y de dispensa de la prescr
- **CSJN, F. 1133. XLI, “Fisco Nacional c/ Transportes 9 de Julio S.A.” (0** (CSJN, 2 arch.) — No puede exagerarse el formalismo hasta admitir una condena por deuda inexistente cuando ello resulta manifiesto de auto
- **"Fisco PBA c/ Buisart, Alicia Beatriz s/ Apremio" (conf. CCASN 2011)** (Camara, 1 arch.) — El momento de la toma de posesion marca la situacion de las partes respecto de las obligaciones impositivas asentadas en
- **Ac. SCBA 3975/20** (SCBA, 1 arch.) — Acuerdo reglamentario de la SCBA que regula la modalidad digital de actuación y firma de las Cámaras (integración del tr
- **Barreto, Alberto Damián y otra c/ Buenos Aires, Provincia de y otro s/** (CSJN, 1 arch.) — La CSJN admite la posibilidad de revisar sus propias doctrinas para adecuarlas a soluciones más justas, ponderando la se
- **CACyC Mar del Plata, Sala III, "OSSE c/ Moran Adolfo y otro s/ Apremio** (Camara, 1 arch.) — La interpelacion autentica del art. 3986 CC debe identificar con precision la deuda y los periodos, y hacerse antes de v
- **CC0001 Quilmes, 13620, RSD 63-11, “Pereyra Arturo c/ Garle Gastón s/ A** (Camara, 1 arch.) — El órgano jurisdiccional puede pronunciarse de oficio sobre la falta de legitimación para obrar sin infringir el princip
- **CC0001 San Isidro, 57729, RSI-79-92, “Lugani José Luis c/ Priz Enrique** (Camara, 1 arch.) — Define la falta de legitimación para obrar activa o pasiva según la aptitud que la ley sustancial reconoce respecto de l
- **CC0101 LP, causa 225655, RSD-300-96, 1-10-1996** (Camara, 1 arch.) — Si se interpuso recurso administrativo, la excepcion de pendencia exige dos recaudos: que el recurso haya sido concedido
- **CC0102 LP "Fama, Domingo c/ Gigena, Juan s/ D. y Perjuicios"** (Camara, 1 arch.) — El momento de la toma de posesion del inmueble determina quien es el obligado al pago de las cargas impositivas devengad
- **CC0201 LP, causa 119197, RSD 187/15, 17/11/2015, "Ministerio de Trabaj** (Camara, 1 arch.) — Pese al ámbito limitado del apremio, nada impide verificar circunstancias que determinen la inexistencia de la deuda; lo
- **CC0201 La Plata, causa 136526 (11/07/2024)** (Camara, 1 arch.) — En los juicios de apremio son impropios los planteos que dependen de la constatación de circunstancias fácticas sobre la
- **CCA Mar del Plata, 1598-MP1 "Capiel" (9-II-2010)** (Camara, 1 arch.) — Precedente de la Cámara CA de Mar del Plata que aplica la doctrina Filcrosa sobre prescripción de tributos locales.
- **CCA Mar del Plata, B-502-BB1 "Microcontrol SRL" (10/9/2009)** (Camara, 1 arch.) — Cada anticipo del Impuesto sobre los Ingresos Brutos es exigible individualmente y el cómputo de la prescripción comienz
- **CCA Mar del Plata, P-1074-BB1 "Patagonia Motors S.A." (15-IX-2009)** (Camara, 1 arch.) — Precedente de la Cámara CA de Mar del Plata que aplica la doctrina Filcrosa sobre prescripción de tributos locales.
- **CCA Mar del Plata, P-11365-BB1 "Fisco de la Pcia. de Bs. As. c. Bahia ** (Camara, 1 arch.) — Procede la ejecución de las multas por omisión cuando no han sido objetadas ni se planteó nada dirigido a repeler su cob
- **CCA Mar del Plata, P-1756-BB1 "Calabró" (04-V-2010)** (Camara, 1 arch.) — Precedente de la Cámara CA de Mar del Plata que aplica la doctrina Filcrosa sobre prescripción de tributos locales.
- **CCA Mar del Plata, P-2146-MP2 "Fisco de la Pcia. de Bs. As. c/ Tio Jua** (Camara, 1 arch.) — Los Estados provinciales deben adecuar su regulación de la prescripción a las pautas del Código Civil (jerarquía normati
- **CCALP N° 14.629 ("Fisco c. Suriano")** (Camara, 1 arch.) — Por la anualidad del tributo (IIBB), el plazo de prescripcion corre desde el vencimiento del ejercicio fiscal anual (cri
- **CCALP N° 16.064 ("Fisco c/ Queresima")** (Camara, 1 arch.) — El plazo de prescripcion del IIBB corre desde el vencimiento del ejercicio fiscal anual (criterio CCALP).
- **CCALP N° 25.423 ("Fisco c. Finexcor")** (Camara, 1 arch.) — El plazo de prescripcion del IIBB corre desde el vencimiento del ejercicio fiscal anual (criterio CCALP).
- **CCALP nº 12.123, 13.870, 13.566 y 14.006 (citadas solo por numero)** (Camara, 1 arch.) — Debe excluirse en el calculo de la prescripcion cualquier forma de computo que no tome en cuenta la totalidad del period
- **CCALP, causa n° 12.12X, sent. 7-12-2011; y n° 14.355, sent. 8-10-2013** (Camara, 1 arch.) — El impuesto sobre los IIBB es un tributo anual cuya determinacion definitiva se realiza al cierre del periodo fiscal.
- **CCAMDP "Fisco PBA c/ Francano, Carlos Guillermo s/ Apremio"** (Camara, 1 arch.) — Si el Fisco reclama tributos al expropiado tras la desposesion, le haria cargar con el resarcimiento debido; la toma de 
- **CCAMP G-619-BB1 ("Alvarez"), sent. 1-IX-2009** (Camara, 1 arch.) — Obtenida la suspension del acto determinativo que da sustento al titulo, el contribuyente puede pedir al juez del apremi
- **CCAMP P-2957-AZ1 ("Pecaut"), sent. 16-VIII-2012** (Camara, 1 arch.) — Los actos interruptivos y suspensivos del curso de la prescripcion deben ser invocados y probados por quien intente hace
- **CCAMP P-6004-MP2 ("Barroso"), sent. 3-IX-2015** (Camara, 1 arch.) — La novel regulacion civil y comercial no rige relaciones juridicas nacidas y extinguidas bajo la legislacion civil anter
- **CCAMP P-807-BB1 ("Ferreteria Argentina SRL"), sent. 26-II-2009** (Camara, 1 arch.) — El debate constitucional de normas fiscales es procedente en el apremio si el tema puede resolverse con las constancias 
- **CCAMP, C-3584-BB1 "Avila" (sent. 01-VIII-2013)** (Camara, 1 arch.) — Cuando dos actos administrativos conforman un complejo decisorio que es objeto unico de impugnacion, las conclusiones se
- **CCAMP, P-10678-MP2, “Cundir S.A.” (27/04/2021)** (Camara, 1 arch.) — El recurso de reconsideración no interrumpe ni suspende el plazo de prescripción de las obligaciones tributarias.
- **CCAMP, P-2957-AZ1, “Pecaut” (16-VIII-2012)** (Camara, 1 arch.) — La prohibición de declarar de oficio la prescripción (art. 3964 CC) se aplica también a los actos interruptivos, suspens
- **CCAMP, P-6004-MP2, “Barroso” (3-IX-2015)** (Camara, 1 arch.) — El nuevo Código Civil y Comercial no rige relaciones jurídicas nacidas y extinguidas bajo la ley civil anterior (art. 7 
- **CCAMP, causa P-3601-MP1, “Alvarez” (III-2013)** (Camara, 1 arch.) — Ignorar las constancias de autos por limitaciones formales consagra una solución alejada de la realidad comprobada y obl
- **CCAMP, causa P-400-DO1, “Fernández” (2-IX-2008)** (Camara, 1 arch.) — Los obstáculos formales no pueden llevar al juzgador a dar la espalda a la realidad objetiva de la causa; morigeración d
- **CCASM causa n° 1849, res. del 7/12/09; causa n° 6273, res. del 5/10/17** (Camara, 1 arch.) — Ante imposicion de costas al Fisco provincial no corresponde regular honorarios a sus letrados apoderados (art. 18 Dec-L
- **CCASM causa n° 1939, sent. del 17/11/09** (Camara, 1 arch.) — Los magistrados deben realizar el test de constitucionalidad en todos los procesos, incluso el apremio.
- **CCASM causa n° 1987, sent. del 18/5/10** (Camara, 1 arch.) — El caracter sumario del apremio no obsta a asegurar las garantias constitucionales (tutela judicial y defensa).
- **CCASM causa n° 2361, sent. del 9/12/10** (Camara, 1 arch.) — La inhabilidad de titulo cuestiona la idoneidad del cartular por ausencia de recaudos extrinsecos.
- **CCASM causa n° 287/2005, sent. del 9/12/05** (Camara, 1 arch.) — La excepcion de inhabilidad de titulo puede fundarse en la falta de legitimacion pasiva.
- **CCASM causa n° 3426/12, sent. del 14/3/13** (Camara, 1 arch.) — Reitera que el juez solo debe tratar los argumentos esenciales y decisivos.
- **CCASM causa n° 664/06, sent. del 19/9/06; causa n° 823/2006, sent. del** (Camara, 1 arch.) — Reiteran el concepto de doctrina legal emanada de la SCBA y su obligatoriedad.
- **CCASN "Fisco de la PBA c/ Cantelmi, Ana L. s/ Apremio"** (Camara, 1 arch.) — Aun en la ejecucion fiscal se pueden verificar circunstancias que determinen la inexistencia de la deuda para evitar el 
- **CCASN "Fisco de la PBA c/ Dauach, Jorge Antonio s/ Apremio Provincial"** (Camara, 1 arch.) — No corresponde exigir al contribuyente la deuda de un inmueble cuya posesion entrego hace mas de treinta años, habiendo 
- **CCASN "Fisco de la PBA c/ Integer Praestatio s/ Apremio Provincial"** (Camara, 1 arch.) — En similar sentido, no debe admitirse condena por deuda inexistente en el apremio cuando ello resulta manifiesto.
- **CCASN (Brambilla, Adan Reynaldo c/ Min. Economia)** (Camara, 1 arch.) — La Camara desestima la solidaridad tributaria de directores por afectacion del debido proceso.
- **CCASN (Casarino, Rodolfo Mario c/ Fisco PBA)** (Camara, 1 arch.) — Conforme el precedente Raso, corresponde al Fisco demostrar la responsabilidad de los obligados solidarios por la deuda.
- **CCASN (Fisco PBA c/ Matijacevich s/ Apremio)** (Camara, 1 arch.) — El rigorismo formal del apremio cede cuando de las constancias surge manifiestamente que la deuda es inexistente.
- **CCASN (Fisco PBA c/ NBO NEO BULK Operator SRL s/ Apremio, Exp. 10.257)** (Camara, 1 arch.) — La Alzada admitio la inhabilidad de titulo por falta de legitimacion pasiva, declarando inconstitucionales los arts. 21 
- **CCASN (Rodriguez, Gustavo c/ PBA)** (Camara, 1 arch.) — La Camara desestima la solidaridad reprochada a directores a la luz del debido proceso.
- **CCASN (Sitta, Omar Daniel c/ PBA)** (Camara, 1 arch.) — La carga de probar la falta de responsabilidad solidaria de los directores recae sobre el Fisco.
- **CCMP, "Bonfini, José c/ Santa Lucía s/ Ejecución" (16.9.03)** (Camara, 1 arch.) — El juzgador debe examinar la sustancia de las defensas según su verdadera significación jurídica (iura novit curia).
- **CCMP, "Coop. Arbolita c/ Quiles s/ Ejecución" (7.11.00)** (Camara, 1 arch.) — La errónea denominación de la excepción no impide considerar la defensa opuesta (iura novit curia).
- **CCMP, "Hass, Samuel c/ Junco, José y otros s/ Ejecución" (7.2.89)** (Camara, 1 arch.) — Por el principio iura novit curia el juez debe dar a la defensa opuesta la calificacion que corresponda, mas alla de su 
- **CNCom., Sala A, "Banco Francés del Río de la Plata", 14/9/1988 (JA 198** (Camara, 1 arch.) — El rechazo del apremio por inhabilidad de título no obsta a una ejecución posterior con un nuevo certificado que reúna l
- **CSJN "DGI c/ Pesquera Alenfish S.A."** (CSJN, 1 arch.) — Reitera que no debe admitirse una condena por deuda inexistente en el apremio aun ponderando solo las formas extrinsecas
- **CSJN "Ullate"** (CSJN, 1 arch.) — Si se admite limitacion de competencia provincial en plazos de prescripcion, ello debe extenderse coherentemente al comp
- **CSJN C.3491.XLII ("Caja Complementaria de Prevision para la Actividad ** (CSJN, 1 arch.) — La suspension de la prescripcion por constitucion en mora autentica no exige solemnidad, basta una interpelacion efectiv
- **CSJN D. 461-XXII “DGI c/ Ángelo Paolo”** (CSJN, 1 arch.) — Atenuacion del rigor del apremio ante inexistencia manifiesta de la deuda.
- **CSJN D.461.XXII, "DGI c/ Angelo Paolo"** (CSJN, 1 arch.) — Si bien en principio solo se examinan las formas extrinsecas del titulo, no puede exagerarse el formalismo hasta admitir
- **CSJN, "Alpha Shipping"** (CSJN, 1 arch.) — Plazo de prescripcion de 2 años para multas (art. 65 inc. 4 Cod. Penal).
- **CSJN, "Cooperativa Entrerriana de Productores Mineros Ltda. s/ infr. l** (CSJN, 1 arch.) — Nadie puede ponerse en contradicción con una posición deliberada, jurídicamente relevante y eficaz (doctrina de los acto
- **CSJN, C.3491.XLII, “Caja Complementaria de Previsión para la Actividad** (CSJN, 1 arch.) — La suspensión de la prescripción (art. 3986 CC) requiere una interpelación auténtica y efectiva al deudor, sin necesidad
- **CSJN, D. 461-XXII, “DGI c/ Ángelo Paolo” (22/10/1991)** (CSJN, 1 arch.) — Se atenúa el rigor del apremio cuando se evidencia de manera manifiesta la inexistencia de la deuda.
- **Cam. Apel. Cont. Adm. Mar del Plata, P-1074-BB1 ("Patagonia Motors S.A** (Camara, 1 arch.) — Ejemplo del patron de juzgamiento que sigue la doctrina Filcrosa desde los inicios de la Camara.
- **Cam. Apel. Cont. Adm. Mar del Plata, P-11145-MP1 ("Frigorifico de la C** (Camara, 1 arch.) — Ejemplo de continuidad del patron de juzgamiento de la Camara (Filcrosa).
- **Cam. Apel. Cont. Adm. Mar del Plata, P-11722-DO1 ("Austral S.A.")** (Camara, 1 arch.) — Para periodos anteriores al CCyC corresponde examinar la prescripcion bajo el Codigo Civil, previa inconstitucionalidad 
- **Cam. Apel. Cont. Adm. Mar del Plata, P-11991-MP2E ("Frigorifico de la ** (Camara, 1 arch.) — Lineamientos sobre la incidencia del recurso de reconsideracion en la prescripcion desde la perspectiva del Codigo Fisca
- **Cam. Apel. Cont. Adm. Mar del Plata, P-13127-MP2E ("Frigorifico de la ** (Camara, 1 arch.) — Opinion propia del Dr. Mora (dejada a salvo) sobre prescripcion, distinta del criterio mayoritario que adopta en este ca
- **Cam. Apel. Cont. Adm. Mar del Plata, P-1598-MP1 ("Capiel")** (Camara, 1 arch.) — Ejemplo del patron de juzgamiento de la Camara conforme la doctrina Filcrosa.
- **Cam. Apel. Cont. Adm. Mar del Plata, P-1756 ("Calabro")** (Camara, 1 arch.) — Ejemplo del patron de juzgamiento de la Camara conforme la doctrina Filcrosa.
- **Cam. Apel. Cont. Adm. Mar del Plata, P-2866-MP2 ("Jewerowicz")** (Camara, 1 arch.) — El plazo de prescripcion quinquenal corre desde la exigibilidad del anticipo (arts. 3956 y 4027 inc. 3 CC).
- **Cam. Apel. Cont. Adm. Mar del Plata, P-2912-MP2 ("Barragan y Cia.")** (Camara, 1 arch.) — Ejemplo del patron de juzgamiento de la Camara conforme la doctrina Filcrosa.
- **Cam. Apel. Cont. Adm. Mar del Plata, P-2914-BB1 ("Scattoni")** (Camara, 1 arch.) — Los planteos introducidos recien en la alzada son reflexion tardia, inhabil para fundar el recurso de apelacion.
- **Cam. Apel. Cont. Adm. Mar del Plata, P-2957-AZ1 ("Pecaut")** (Camara, 1 arch.) — La prohibicion de declarar oficiosamente la prescripcion (art. 3964 CC) rige tambien para interrumpir, suspender o dispe
- **Cam. Apel. Cont. Adm. Mar del Plata, P-3230-MP2 ("Petrolera Mar del Pl** (Camara, 1 arch.) — El art. 159 del Codigo Fiscal es incompatible con la ley de fondo y perjudica la defensa de los apremiados.
- **Cam. Apel. Cont. Adm. Mar del Plata, P-5887-MP1 ("Hidalgo")** (Camara, 1 arch.) — Los argumentos tardios introducidos en la alzada son inhabiles para fundar el recurso de apelacion.
- **Cam. Apel. Cont. Adm. Mar del Plata, P-8658-MP2 ("Barrientos")** (Camara, 1 arch.) — Ejemplo de que el patron de juzgamiento (Filcrosa) se mantuvo pese a cambios en la integracion del tribunal.
- **Cam. Apel. Cont. Adm. Mar del Plata, P-8780-DO1 ("Bebidas Solis S.R.L.** (Camara, 1 arch.) — Ejemplo de continuidad del patron de juzgamiento de la Camara (Filcrosa).
- **Cam. Apel. Cont. Adm. Mar del Plata, P-8866-MP2 ("Salta 933 S.A.")** (Camara, 1 arch.) — Ejemplo de continuidad del patron de juzgamiento de la Camara (Filcrosa).
- **Cam. Apel. Cont. Adm. Mar del Plata, P-9813-NE1 ("Betz")** (Camara, 1 arch.) — Ejemplo de continuidad del patron de juzgamiento de la Camara (Filcrosa).
- **Camara Civ. y Com. Mar del Plata ("Monroe America S.A.")** (Camara, 1 arch.) — Los actos suspensivos e interruptivos del plazo para accionar deben cumplirse antes del vencimiento del termino.
- **Camara Civ. y Com. San Isidro ("Arenera Dique Lujan S.A.")** (Camara, 1 arch.) — Los actos suspensivos e interruptivos del plazo para accionar deben cumplirse antes del vencimiento del termino.
- **Camara Cont. Adm. Mar del Plata C-10322-BB1 ("Diaz")** (Camara, 1 arch.) — Habilita suscribir la sentencia sin intervencion de uno de los jueces (en uso de licencia), arts. 47 y 48 ley 5.827.
- **Camara Cont. Adm. Mar del Plata P-1074-BB1 ("Patagonia Motors S.A.")** (Camara, 1 arch.) — La Camara sigue la doctrina Filcrosa sobre la competencia nacional para regular la prescripcion.
- **Camara Cont. Adm. Mar del Plata P-11355-MP1 ("Briela S.R.L.")** (Camara, 1 arch.) — La Camara reitera la doctrina Filcrosa en materia de prescripcion tributaria local.
- **Camara Cont. Adm. Mar del Plata P-2146-MP2 ("Tio Juan S.R.L.")** (Camara, 1 arch.) — El art. 160 Cod. Fiscal (interrupcion por nuevas infracciones) y la suspension anual del art. 161 no amplian ilegitimame
- **Camara Cont. Adm. Mar del Plata P-2531-BB1 ("Fioriti Garaban S.R.L.")** (Camara, 1 arch.) — Aplica el plazo prescriptivo quinquenal (art. 157 Cod. Fiscal / 4027 inc. 3 CC) a obligaciones pagaderas por periodos.
- **Camara Cont. Adm. Mar del Plata P-2866-MP2 ("Jewerowicz")** (Camara, 1 arch.) — El plazo de prescripcion quinquenal corre desde que cada periodo se vuelve exigible individualmente (arts. 3956 y 4027 i
- **Camara Cont. Adm. Mar del Plata P-3166-BB1 ("Senra")** (Camara, 1 arch.) — La interposicion de recurso ante el Tribunal Fiscal priva de firmeza a la determinacion e impide el inicio del juicio de
- **Camara Cont. Adm. Mar del Plata P-3230-MP2 ("Petrolera Mar del Plata S** (Camara, 1 arch.) — La prescripcion se examina bajo el Codigo Civil cuando los preceptos del Codigo Fiscal resultan incompatibles y perjudic
- **Camara Cont. Adm. Mar del Plata P-3788-MP2 ("A & J Star S.R.L.")** (Camara, 1 arch.) — La dispensa de la prescripcion esta condicionada a interponer la accion ejecutiva dentro de los 3 meses de desaparecido 
- **Camara Cont. Adm. Mar del Plata P-4225-BB1 ("Cerella")** (Camara, 1 arch.) — No procede la dispensa de la prescripcion si la circunstancia invocada acaecio luego de transcurrido el plazo legal para
- **Camara Cont. Adm. Mar del Plata P-4891-BB1 ("Alsur Bahia S.A.")** (Camara, 1 arch.) — El plazo prescriptivo unico y comun del Cod. Fiscal para aplicar y reclamar multas no se contrapone con la doctrina Filc
- **Camara Cont. Adm. Mar del Plata P-502-BB1 ("Microcontrol S.R.L.")** (Camara, 1 arch.) — Cada anticipo del Impuesto sobre los Ingresos Brutos es exigible individualmente al mes siguiente de su vencimiento; el 
- **Camara Cont. Adm. Mar del Plata P-5067-MP2 ("Mattera")** (Camara, 1 arch.) — Sobre la amplitud del art. 3986 CC para interrumpir la prescripcion y sobre la invalidacion del art. 161 inc. b Cod. Fis
- **Camara Cont. Adm. Mar del Plata P-5294-MP2 ("Onorato")** (Camara, 1 arch.) — Los actos suspensivos e interruptivos del plazo para accionar deben cumplirse antes del vencimiento del termino.
- **Camara Cont. Adm. Mar del Plata P-5534-MP2 ("Clinica Privada Mar del P** (Camara, 1 arch.) — El procedimiento administrativo determinativo del impuesto no tiene efecto interruptivo de la prescripcion por carecer d
- **Camara Cont. Adm. Mar del Plata P-6004-MP2 ("Barroso")** (Camara, 1 arch.) — El nuevo Codigo Civil y Comercial no rige los plazos de prescripcion en curso a su entrada en vigencia; se aplica la ley
- **Camara Cont. Adm. Mar del Plata P-6639-NE1 ("Covine Coop. de Viviendas** (Camara, 1 arch.) — Aplica la ley anterior a la prescripcion en curso; fija criterio sobre el cese del impedimento que habilita la dispensa 
- **Camara Cont. Adm. Mar del Plata P-6703-AZ1 ("Chapaleofu")** (Camara, 1 arch.) — Rechaza usar el nuevo CCyC como pauta interpretativa para desbaratar la doctrina Filcrosa.
- **Camara Cont. Adm. Mar del Plata P-7326-AZ1 ("Balquinta")** (Camara, 1 arch.) — El tramite del procedimiento administrativo determinativo no interrumpe la prescripcion.
- **Camara Cont. Adm. Mar del Plata P-7592-MP2 ("Romanelli y Mendiola SACI** (Camara, 1 arch.) — Rechaza usar el nuevo CCyC para apartarse de la doctrina Filcrosa en plazos de prescripcion en curso.
- **Camara Cont. Adm. Mar del Plata P-7619-MP2 ("Hidalgo")** (Camara, 1 arch.) — Aplica el plazo prescriptivo quinquenal a las obligaciones que deben pagarse por anios o periodos mas cortos.
- **Camara Cont. Adm. Mar del Plata P-7904-AZ1 ("Rigada")** (Camara, 1 arch.) — Los plazos de prescripcion en curso al entrar en vigencia el nuevo digesto se rigen por la ley anterior (art. 2537 CCyC)
- **Camara Cont. Adm. Mar del Plata P-8372-MP1 ("Inda")** (Camara, 1 arch.) — La Camara reitera la doctrina Filcrosa en materia de prescripcion tributaria local.
- **Camara Cont. Adm. Mar del Plata P-9926-AZ1 ("Viafer S.R.L.")** (Camara, 1 arch.) — Los Estados provinciales deben adecuar su regulacion de la prescripcion a las pautas del Codigo Civil (art. 31 CN).
- **Cám. Apel. Azul, causa 32.528, RSI 27/91** (Camara, 1 arch.) — En igual sentido, el apremio no admite el cuestionamiento de la validez de las normas que lo sustentan.
- **Cám. Apel. Civ. y Com. La Plata, Sala II, causa 136526 (RSD 242), sent** (Camara, 1 arch.) — Son impropios en el apremio los planteos que dependen de constatar circunstancias facticas de la determinacion o genesis
- **Cám. Apel. Civ. y Com. La Plata, Sala III, causa 101.832, RSI 291 "Fis** (Camara, 1 arch.) — La inconstitucionalidad de la normativa que sustenta la ejecución desborda la estructura formal del apremio.
- **Cám. Apel. Civ. y Com. Morón, Sala I, causa C. nº 51.855, "Fisco de la** (Camara, 1 arch.) — En el marco restrictivo del apremio debe priorizarse la verdad jurídica objetiva; la presunción de legitimidad del títul
- **Cám. Apel. Cont. Adm. Mar del Plata, causa P-1992-DO1, "Fisco de la Pr** (Camara, 1 arch.) — Procede la excepción de inhabilidad de título por falta de legitimación pasiva en apremio por Impuesto a los Automotores
- **Cám. Apel. Cont. Adm. Mar del Plata, causa P-807-BB1** (Camara, 1 arch.) — En igual sentido, ratifica que la inconstitucionalidad desnaturaliza el estrecho marco cognoscitivo del apremio.
- **Cám. Cont. Adm. Mar del Plata, causa P-7756-MP “A.R.B.A c/ Perez Oscar** (Camara, 1 arch.) — Hizo lugar a la excepcion de pendencia de recurso administrativo y rechazo la ejecucion fiscal.
- **Cám. Cont. Adm. San Martín, causa 1.474/08 “Fisco c/ Binda”** (Camara, 1 arch.) — Las limitaciones procesales no pueden convalidar una condena por deuda inexistente.
- **Cám. Cont. Adm. San Martín, causa 1.699/09 “Fisco c/ Conditi”** (Camara, 1 arch.) — Las limitaciones procesales no pueden convalidar una condena por deuda inexistente.
- **Cám. Cont. Adm. San Martín, causa 1.710/09 “Fisco c/ Barindelli”** (Camara, 1 arch.) — Las limitaciones procesales no pueden convalidar una condena por deuda inexistente.
- **Cám. Cont. Adm. San Martín, causa 10.337/22 “Fisco c/ Desarrolladora E** (Camara, 1 arch.) — Apoya que el principio de realidad economica se vulnera por exigencias formales que ignoran prueba definitoria.
- **Cám. Cont. Adm. San Martín, causa 10.354/22 “Fisco c/ Bayersegu S.A.”** (Camara, 1 arch.) — Apoya el caracter sumarisimo y acotado del juicio de apremio.
- **Cám. Cont. Adm. San Martín, causa 2.645/11 “Fisco c/ Walsh”** (Camara, 1 arch.) — Admite planteos defensivos por falta de cumplimiento de recaudos por las autoridades recaudadoras (pago provisorio / liq
- **Cám. Cont. Adm. San Martín, causa 287/05 “Fisco c/ Thermec S.R.L.”** (Camara, 1 arch.) — Las limitaciones procesales no pueden convalidar una condena por deuda inexistente.
- **Cám. Cont. Adm. San Martín, causa 3.098/12 “Fisco c/ Orlando”** (Camara, 1 arch.) — Admite planteos defensivos por falta de cumplimiento de recaudos por las autoridades recaudadoras.
- **Cám. Cont. Adm. San Martín, causa 3.632/13 “Fisco c/ Gómez”** (Camara, 1 arch.) — Admite planteos defensivos por falta de cumplimiento de recaudos por las autoridades recaudadoras.
- **Cám. Cont. Adm. San Martín, causa 688/06 “Fisco c/ Di Doménica”** (Camara, 1 arch.) — Apoya el caracter sumarisimo y acotado del juicio de apremio.
- **Cám. Cont. Adm. San Martín, causa 8.756/21 “Fisco c/ Rey López”** (Camara, 1 arch.) — Apoya el ambito cognoscitivo acotado del apremio; tambien citada sobre vulneracion del principio de realidad economica p
- **Cám. Cont. Adm. San Nicolás, causa 2544-2017 “Fisco c/ Argenmilla SAIC** (Camara, 1 arch.) — Validar una ejecucion iniciada durante la pendencia del recurso desconoce el andamiaje juridico y viola el derecho de de
- **Cámara "Fisco PBA c/ Hernández, Ricardo s/ Apremio Provincial"** (Camara, 1 arch.) — Confirma que la ejecucion fiscal admite el examen de la inexistencia de la deuda para evitar el rigor formal excesivo.
- **Cámara Cont. Adm. San Martín, causa n° 1.474/08, “Fisco c/ Binda” (13/** (Camara, 1 arch.) — Las limitaciones procesales del apremio no pueden convalidar una condena por deuda inexistente.
- **Cámara Cont. Adm. San Martín, causa n° 1.699/09, “Fisco c/ Conditi” (1** (Camara, 1 arch.) — Las limitaciones procesales del apremio no pueden convalidar una condena por deuda inexistente.
- **Cámara Cont. Adm. San Martín, causa n° 1.710/09, “Fisco c/ Barindelli”** (Camara, 1 arch.) — Las limitaciones procesales del apremio no pueden convalidar una condena por deuda inexistente.
- **Cámara Cont. Adm. San Martín, causa n° 2.645/11, “Fisco c/ Walsh” (25/** (Camara, 1 arch.) — Se admiten planteos defensivos por falta de cumplimiento de recaudos en el pago provisorio de impuestos vencidos / liqui
- **Cámara Cont. Adm. San Martín, causa n° 287/05, “Fisco c/ Therm S.R.L.”** (Camara, 1 arch.) — Las limitaciones procesales del apremio no pueden convalidar una condena por deuda inexistente sin menoscabar garantías 
- **Cámara Cont. Adm. San Martín, causa n° 3.098/12, “Fisco c/ Orlando” (0** (Camara, 1 arch.) — Se admiten planteos defensivos por falta de cumplimiento de recaudos en el pago provisorio / liquidación express.
- **Cámara Cont. Adm. San Martín, causa n° 3.632/13, “Fisco c/ Gómez” (06/** (Camara, 1 arch.) — Se admiten planteos defensivos por falta de cumplimiento de recaudos en el pago provisorio / liquidación express.
- **Cámara Cont. Adm. San Martín, causa n° 688/06, “Fisco c/ Di Doménica” ** (Camara, 1 arch.) — El apremio es proceso sumarísimo de cognición limitada destinado a la rápida percepción de lo adeudado al Estado.
- **Cámara Cont. Adm. San Martín, causa n° 8.756/21, “Fisco c/ Rey López” ** (Camara, 1 arch.) — El apremio es proceso sumarísimo de cognición limitada; también se cita sobre vulneración del principio de realidad econ
- **D.G.I. c. Galimberti, Pedro L. (CFCA Sala I, 15.3.73, LL t.152 f°69.54** (Camara, 1 arch.) — El examen del título cede cuando surge de los autos la inexistencia de la deuda o falta de legitimación.
- **Dials SA c/ Schisterman, Ernesto s/ Ejecutivo (CC0001 QL 13620 RSD-63-** (Camara, 1 arch.) — El boleto de compraventa no basta para transferir el dominio: el adquirente por boleto solo tiene una pretension persona
- **Fisco Nacional c. La Impresora S.R.L. (CFCA Sala III, 22.5.90, DT II-3** (Camara, 1 arch.) — Excepción al examen extrínseco del título cuando se desprende la inexistencia de la deuda.
- **Fisco PBA c/ Dauach Jorge Antonio s/ Apremio (Cám. Cont. Adm. San Nico** (Camara, 1 arch.) — No corresponde exigir al contribuyente la deuda de un inmueble respecto del cual entregó la posesión hace más de treinta
- **Fisco Prov. Buenos Aires c. Maderas Miguet S.A. (CSJN, 14.2.89, DF XLV** (CSJN, 1 arch.) — Excepción al examen formal del título cuando se desprende la inexistencia de la deuda.
- **Fisco de la Provincia c/ Ullate, Alicia Inés (causa F.391 XLVI)** (CSJN, 1 arch.) — Si las provincias no tienen competencia en materia de prescripción para apartarse de los plazos del Congreso, tampoco pa
- **Fisco de la Provincia de Buenos Aires c/ El Chalet SRL s/ apremio prov** (otro, 1 arch.) — Doctrina sobre la nocion de pago documentado exigible para la excepcion de pago total documentado en el apremio.
- **Fisco de la Provincia de Buenos Aires c/ Rossi María Susana s/ apremio** (otro, 1 arch.) — Pago documentado = hecho extintivo acreditado mediante documentos inequivocos emanados del demandante y referidos al tit
- **Fisco de la Provincia de Buenos Aires c/ Tecser S.A. s/ Apremio Provin** (otro, 1 arch.) — Reitera el concepto de pago documentado mediante documentos inequivocos referidos al titulo ejecutado.
- **JCyC N°9 La Plata, "Miguens, José Ignacio y otro c/ Provincia de Bs. A** (otro, 1 arch.) — Sentencia que declaro expropiadas 2,4 has. del predio del actor, base factica para tener por desposeido el inmueble desd
- **M.C.B.A. c. Antonini, Shor Zemborain S.R.L. (CSJN, 10.11.92, DOT XIII-** (CSJN, 1 arch.) — Excepción al examen meramente extrínseco del título ejecutivo ante deuda inexistente.
- **Miguens, José Ignacio y otro c/ Provincia de Bs. As. y otro s/ Expropi** (otro, 1 arch.) — Sentencia de expropiación inversa que declaró expropiada parte del inmueble (2,4 has.) desde el 31/03/2004; antecedente 
- **Monasterio Da Silva, Ernesto** (CSJN, 1 arch.) — La responsabilidad solidaria de administradores societarios por deuda tributaria es subjetiva, derivada de conducta impu
- **Municipalidad de Avellaneda c. Cía Arenera del Norte (C.1°CC La Plata ** (Camara, 1 arch.) — El examen del título ejecutivo cede ante la inexistencia manifiesta de la deuda o falta de legitimación.
- **Municipalidad de Morón c. Deca (CSJN, 20.5.76, ED 68-330)** (CSJN, 1 arch.) — El principio que limita el examen a las formas extrínsecas del título cede ante la inexistencia manifiesta de deuda.
- **OSSE-Obras Sanitarias Sociedad del Estado c/ Morano, Adolfo y otro s/ ** (Camara, 1 arch.) — La interpelación auténtica del art. 3986 CC debe identificar con precisión deuda y períodos y hacerse antes de vencido e
- **Provincia de Buenos Aires c. Hidronor S.E. (CSJN, 20.7.76, LL 1976-D-2** (CSJN, 1 arch.) — Excepción al examen meramente formal del título ejecutivo cuando surge la inexistencia de deuda o falta de legitimación.
- **Resol. Presidencia SCBA 10/20** (SCBA, 1 arch.) — Resolución reglamentaria de la Presidencia de la SCBA sobre notificaciones de oficio por medios electrónicos.
- **SCBA "Fisco de la Provincia de Buenos Aires c/ Recuperación de Crédito** (SCBA, 1 arch.) — El plazo prescriptivo del Fisco no puede alongarse más allá de la fecha del título de la obligación (art. 3956 CC); el a
- **SCBA 'Raso' (voto en minoria del Dr. Negri)** (SCBA, 1 arch.) — Precedente invocado por la demandada: el Dr. Negri (en minoria) sostuvo la inconstitucionalidad del art. 21 del Codigo F
- **SCBA A. 73.85x (Bahia Petroleo SA)** (SCBA, 1 arch.) — Reafirma la preeminencia de la doctrina legal del Maximo Tribunal Provincial sin menoscabo del deber de fallar segun cie
- **SCBA Acuerdo 4.039/21** (SCBA, 1 arch.) — Reglamenta la notificacion a las partes en domicilios electronicos (norma administrativa, no es un fallo).
- **SCBA Acuerdo 4013/21** (SCBA, 1 arch.) — Reglamenta la notificacion por Secretaria electronicamente (norma administrativa, no es jurisprudencia).
- **SCBA Acuerdo 4039** (SCBA, 1 arch.) — Texto ordenado del acuerdo reglamentario de notificacion electronica (norma administrativa, no es jurisprudencia).
- **SCBA B. 57.91x (Transportes y Construcciones SA / Venturino)** (SCBA, 1 arch.) — El juez debe resolver aplicando el derecho vigente (iura novit curia), calificando autonomamente la realidad factica.
- **SCBA, "Fisco de la Provincia de Bs. As. c/ Cabanas, R.A. s/ Apremio" (** (SCBA, 1 arch.) — En el juicio de apremio, salvo excepciones, no puede discutirse el origen del crédito fiscal.
- **SCBA, Ac. y Sent. 1959-IV-169** (SCBA, 1 arch.) — Los fallos del Superior son obligatorios para los tribunales de grado inferior en casos analogos.
- **Tessone, A. J. y Mc Intosch, M. C., Juicio de Apremio, 2a ed., p. 96** (otro, 1 arch.) — El medio habitual para cancelar y acreditar tributos son las boletas de la Administracion con sello de entidades bancari

## Acordadas (NO jurisprudencia — fuera del corpus)

- **Ac. 4039** (3 arch.)
- **Ac. 4013** (3 arch.)
- **Ac. 3397** (2 arch.)
- **Ac. 4119** (1 arch.)

# monTek by Lutarym

[Deutsch](README.md) | [English](README.en.md) | [Français](README.fr.md) | **Español** | [日本語](README.ja.md)

Integración de Home Assistant para el soporte de techo motorizado para TV de monTEK. Controla el soporte directamente por la red local (protocolo Tuya 3.5, TinyTuya), sin la nube de Tuya.

## Instalación

### Con HACS

1. Abrir HACS, luego el menú de arriba a la derecha y después *Repositorios personalizados* (*Custom repositories*)
2. Introducir la URL `https://github.com/Lutarym/monTek-by-Lutarym`, categoría *Integración*
3. Buscar *monTek by Lutarym* e instalarla
4. Reiniciar Home Assistant

### Manualmente

Copiar la carpeta `custom_components/montek_tv_mount` en el directorio `config`, de modo que exista la ruta `config/custom_components/montek_tv_mount/manifest.json`. Después, reiniciar Home Assistant.

## Configuración

1. Asignar al soporte una dirección IP fija en el router.
2. Configuración > Dispositivos y servicios > Añadir integración > **monTek by Lutarym**.
3. Introducir la dirección IP (*IP address*), el identificador del dispositivo (*Device ID*) y la clave local (*Local key*). Para comprobarlos solo se lee el estado; el soporte no se mueve.

La sección [Encontrar el Device ID y la clave local](#encontrar-el-device-id-y-la-clave-local) explica dónde obtener estos dos valores. Home Assistant guarda la clave en su configuración, por lo que también está en las copias de seguridad.

La dirección IP y la clave local se pueden cambiar más tarde con «Reconfigurar».

## Encontrar el Device ID y la clave local

Ambos están en la plataforma para desarrolladores de Tuya. El acceso es gratuito y solo se necesita una vez; después, la integración funciona sin la nube. Tuya cambia sus menús de vez en cuando, por lo que algunos nombres pueden ser distintos (a fecha de enero de 2027).

### 1. Vincular el soporte en la aplicación

El soporte debe estar configurado en la aplicación **Smart Life** o **Tuya Smart**, con una cuenta real y no como invitado.

### 2. Crear una cuenta de desarrollador y un proyecto

1. Registrarse en [iot.tuya.com](https://iot.tuya.com/). Es una cuenta aparte; los datos de acceso de la aplicación no sirven aquí.
2. Elegir *Cloud* > *Development* > **Create Cloud Project**.
3. Introducir cualquier nombre y elegir **Smart Home** tanto en *Industry* como en *Development Method*.
4. En *Data Center*, elegir la región de la cuenta de la aplicación. Para España suele ser **Central Europe Data Center**; para México y Argentina, **Western America Data Center**. Tuya publica una [lista de todos los países](https://github.com/tuya/tuya-home-assistant/blob/main/docs/regions_dataCenters.md).
5. Confirmar los servicios API propuestos. **IoT Core** debe estar incluido.

### 3. Vincular la cuenta de la aplicación

1. En el proyecto, abrir la pestaña *Devices* y luego **Link Tuya App Account** (o *Link App Account*) > **Add App Account**. Aparece un código QR.
2. En la aplicación, abrir el escáner arriba a la derecha en la pestaña del perfil (*Me*), escanear el código QR y confirmar.
3. Si se pregunta, elegir *Automatic* y *Read Only Status*. Es suficiente para leer los valores.

### 4. Copiar el Device ID

El soporte aparece ahora en la lista de dispositivos de la pestaña *Devices*, normalmente como «Motorized TV Solution». La columna **Device ID** contiene el identificador del dispositivo.

### 5. Obtener la clave local

1. Abrir *Cloud* > **API Explorer** y seleccionar arriba el mismo centro de datos que en el proyecto.
2. En *Device Management*, elegir **Query Device Details**.
3. Introducir el identificador del dispositivo en `device_id` y pulsar **Submit Request**.
4. En la respuesta, el campo **`local_key`** está dentro de `result`:

```json
{
  "result": {
    "id": "TU_DEVICE_ID",
    "local_key": "TU_CLAVE_LOCAL"
  },
  "success": true
}
```

Copiar el valor sin las comillas. Tiene exactamente 16 caracteres y puede contener caracteres especiales.

**Mantener la clave local en secreto.** Quien la conozca y esté en la misma red puede controlar el soporte. No debe aparecer en capturas de pantalla, incidencias ni foros.

### Si algo no funciona

| Problema | Solución |
|---|---|
| No hay dispositivos en la lista | Suele deberse a un centro de datos incorrecto. Añadir otro al proyecto, por ejemplo *Western Europe*, y volver a vincular la cuenta de la aplicación. |
| No se puede escanear el código QR | Recargar la página. Desactivar las extensiones de modo oscuro del navegador. |
| `No permissions` o suscripción caducada | La prueba gratuita de *IoT Core* es limitada en el tiempo. Solicitar **Extend Trial Period** en *Cloud* > *Cloud Services* > *IoT Core*. Una integración ya configurada sigue funcionando sin la ampliación. |
| La integración indica más tarde una clave incorrecta | Al volver a vincular el soporte en la aplicación se crea una nueva clave local. Repetir el paso 5 e introducir la nueva clave en Home Assistant. |

## Controles

La interfaz de la integración está disponible en alemán e inglés. Aquí se indican los nombres de los botones en inglés con su significado.

| Botón | Significado | DP | Valor |
|---|---|---|---|
| Up | Subir | 101 | `move_up` |
| Down | Bajar | 101 | `move_down` |
| Stop | Parar | 101 | `move_stop` |
| Default position | Posición predeterminada | 101 | `move_default` |
| Center position | Posición central | 103 | `recall_home` |
| Recall position 1–3 | Ir a la posición guardada 1 a 3 | 103 | `recall1`–`recall3` |
| Save position 1–3 | Guardar la posición 1 a 3 | 103 | `mem1`–`mem3` |

**Nota:** el funcionamiento de «Default position» puede depender del modelo. En un soporte con el identificador `P:PLB-M07 T:2025.06`, el botón no provocó ningún movimiento; todos los demás botones funcionan en él.

Además, hay dos sensores de diagnóstico para el error 1 y el error 2 (DP 105).

**Usar la memoria:** mover el soporte a la posición deseada, pulsar «Stop» y después «Save position 1». La posición guardada se sobrescribe sin pedir confirmación. Por eso los botones para guardar están en «Configuración», en la página del dispositivo, y no en el panel automático.

## Comportamiento

- Al iniciar, recargar y consultar solo se leen datos. Un comando solo se envía al pulsar un botón.
- «Up» y «Down» mueven el soporte hasta que se pulsa «Stop» o el soporte se detiene por sí mismo.
- Los comandos de movimiento y de guardado se envían exactamente una vez. Si falta la confirmación, aparece un mensaje de error en lugar de un segundo movimiento.
- «Stop» envía `move_stop`, nunca `cancel`, hasta tres veces si no hay confirmación. El botón sigue disponible incluso tras una consulta fallida. Sin conexión de red no puede detener el soporte: tener a mano el mando a distancia.
- El estado se lee cada 30 segundos. Si no se puede acceder al soporte, los demás botones aparecen como «no disponible» hasta que vuelve a responder.
- La posición, los finales de carrera y el movimiento no se muestran, porque hasta ahora el soporte no los comunica.

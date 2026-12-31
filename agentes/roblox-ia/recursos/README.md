# Recursos de Roblox IA

El paquete original de Cimientos está en `privados/mi-canal/`. Sus 228 archivos se conservan intactos. Esta carpeta privada y las dependencias de trabajo se excluyen del repositorio. La [huella del original y su inventario](../investigacion/base-original.json) permiten comprobar la copia.

Desde `agentes/roblox-ia/`, cuando ya existe la carpeta, verificá el original sin iniciar la animación.

```powershell
python -B -m reals.motor verificar
```

En otro equipo que cuente con el mismo ZIP provisto por el titular, el adaptador permite recuperar el árbol original en esta ubicación. Este paso valida la huella y no ejecuta el instalador del ZIP.

```powershell
python -B -m reals.motor verificar --zip "$HOME/Downloads/mi-canal.zip"
```

Los cambios a la escena se hacen en [producción](../produccion/README.md). La copia de trabajo se construye en `.local/motor/` dentro del agente. La [guía de preparación](../guias/vps.md) incluye dependencias, archivos de voz y el ensayo de capacidad. Las credenciales del bot se conservan fuera del proyecto.

import ipywidgets as w
import os
from IPython.display import display, clear_output
import ipywidgets as w
import pandas as pd
from rapidfuzz import fuzz, process
#!pip install rapidfuzz > /dev/null




class MergeBP:
    def __init__(self):

        self.archivos = []
        self.df1 = pd.DataFrame()
        self.df2 = pd.DataFrame()
        #boton refrescar
        self.read_btn = w.Button(description='Refrescar', button_style='primary')
        #dropdowns de archivos
        self.archivo1 = w.Dropdown(options=self.archivos, description='Archivo 1', layout=w.Layout(width='50%'))
        self.archivo2 = w.Dropdown(options=self.archivos, description='Archivo 2', layout=w.Layout(width='50%'))

        #Leer datos
        self.read_data = w.Button(description='Leer datos', button_style='primary')
        self.read_data.on_click(self.leer_datos)

        #dropwdowns de columnas
        self.l_col_nom = w.Dropdown(options=list(self.df1.columns),description='Archivo 1' ,layout=w.Layout(width='50%'))
        self.r_col_nom= w.Dropdown(options=list(self.df2.columns), description='Archivo 2', layout=w.Layout(width='50%'))

        #umbral
        self.umbral = w.IntSlider(
            value=90,      # Valor inicial con el que aparece
            min=1,         # Valor mínimo posible
            max=100,       # Valor máximo posible
            step=1,        # Incremento al mover la barra
            description='Porcentaje:', # Etiqueta que aparece al lado
            #style={'description_width': 'initial'} # Ajusta el ancho de la descripción
        )

        #dropwdowns de cedulas
        self.l_col_id = w.Dropdown(options=list(self.df1.columns), description='Archivo 1', layout=w.Layout(width='50%'))
        self.r_col_id= w.Dropdown(options=list(self.df2.columns), description='Archivo 2', layout=w.Layout(width='50%'))


        #boton de merge
        self.merge_btn = w.Button(description='Cruzar Datos', button_style='primary')
        self.merge_btn.on_click(self.merge)

        self.out = w.Output()


    def ui(self):
        # El botón necesita saber qué función llamar
        self.read_btn.on_click(self.refrescar)

        # La interfaz de usuario simplemente organiza los widgets ya creados
        ui_layout = w.VBox([
            w.HTML('<h3 style="text-align: center;">Merge interactivo</h3>'),
            self.read_btn,
            w.HTML('<br>'),
            
            w.HBox([self.archivo1, self.archivo2]),
            w.HTML('<br>'),
            self.read_data,
            w.HTML('<br>'),
            w.Label(value='Seleccione las columnas con los nombres de las personas'),
            w.HBox([self.l_col_nom, self.r_col_nom]),
            w.HTML('<br>'),
            w.Label(value='Seleccione las columnas con las cédulas de las personas'),
            w.HBox([self.l_col_id, self.r_col_id]),
            w.HTML('<br>'),
            w.Label(value='Porcentaje de coincidendia entre nombres'),
            self.umbral,
            w.HTML('<br>'),
            self.merge_btn,
            self.out
        ], layout=w.Layout(align_items='center'))
        display(ui_layout)

        #Llama a refrescar una vez al inicio para poblar la lista
        self.refrescar()

    def leer_datos(self, b=None):
        self.df1=pd.read_csv(self.archivo1.value) if self.archivo1.value.endswith('.csv') else pd.read_excel(self.archivo1.value)
        self.df2=pd.read_csv(self.archivo2.value) if self.archivo2.value.endswith('.csv') else pd.read_excel(self.archivo2.value)


        self.l_col_nom.options = list(self.df1.columns)
        self.r_col_nom.options = list(self.df2.columns)

        self.l_col_id.options = list(self.df1.columns)
        self.r_col_id.options = list(self.df2.columns)


    def refrescar(self, b=None):
        """
        Esta función ahora hace dos cosas:
        1. Obtiene la lista de archivos.
        2. Asigna esa lista a la propiedad 'options' de los dropdowns.
        """
        #Obtener la nueva lista de archivos
        self.archivos = [f for f in os.listdir() if f.endswith(('.csv', '.xlsx', '.xls'))]

        #Actualizar las opciones de los widgets existentes
        self.archivo1.options = self.archivos
        self.archivo2.options = self.archivos


    def merge(self,b=None):
        with self.out:
            print("Cruzando los Datos...")

            l=self.df1
            r=self.df2
            l_col_id=self.l_col_id.value
            l_col_nom=self.l_col_nom.value
            r_col_id=self.r_col_id.value
            r_col_nom=self.r_col_nom.value
            umbral=int(self.umbral.value)

            l[l_col_nom]=l[l_col_nom].str.lower().str.replace(",","")
            r[r_col_nom]=r[r_col_nom].str.lower().str.replace(",","")

            l[l_col_id]=l[l_col_id].astype(str).str.replace("-",'').map(lambda x: str(int(x)))
            r[r_col_id]=r[r_col_id].astype(str).str.replace("-",'').map(lambda x: str(int(x)))

            #cruzamos por similitud en los nombres
            l['temp']=1
            r['temp']=1

            cruce_nombres=pd.merge(l,r,on='temp').drop('temp',axis=1)

            cruce_nombres=cruce_nombres[cruce_nombres[[l_col_nom,r_col_nom]].apply(lambda x : fuzz.token_set_ratio(x[l_col_nom], x[r_col_nom])>=umbral,axis=1)]
            cruce_nombres["Tipo de Cruce"]="Nombre"
            #cruzamos por cedulas
            cruce_cedulas=l.merge(r,left_on=l_col_id,right_on=r_col_id,how='inner')
            cruce_cedulas["Tipo de Cruce"]="Cedula"

            #unimos ambos resultados
            cruce=pd.concat([cruce_cedulas,cruce_nombres]).drop_duplicates()

            cruce['Cedulas Identicas']=cruce[['Cédula','Número_de_identificación']].apply(lambda x : x['Cédula']==x['Número_de_identificación'],axis=1)

            cruce.to_excel('cruce.xlsx',index=False)


            print("Cruce Exitoso")

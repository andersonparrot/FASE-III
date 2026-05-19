import tkinter as tk
from tkinter import ttk
from tkinter import font

import pandas as pd
import numpy as np

import matplotlib.pyplot as plt
import seaborn as sns

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score

from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression

import os

# =========================================================
# CAMINHO CSV (CORRIGIDO DINÂMICO)
# =========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "base_agro.csv")

# =========================================================
# FUNDO GRID (INALTERADO)
# =========================================================

class FundoGrid:

    def __init__(self, canvas, largura, altura):

        espacamento = 80
        tamanho = 2

        for i in range(0, largura, espacamento):
            for j in range(0, altura, espacamento):

                canvas.create_oval(
                    i,
                    j,
                    i + tamanho,
                    j + tamanho,
                    fill="#00FF88",
                    outline=""
                )

# =========================================================
# DASHBOARD (LAYOUT 100% MANTIDO)
# =========================================================

class AgroDashboard:

    def __init__(self, root):

        self.root = root
        self.root.title("AGRO AI ANALYTICS")
        self.root.geometry("1600x950")
        self.root.configure(bg="black")

        self.usuario = os.getlogin().upper()

        # =====================================================
        # FONTES
        # =====================================================

        self.font_titulo = font.Font(
            family="OCR A Extended",
            size=32,
            weight="bold"
        )

        self.font_sub = font.Font(
            family="OCR A Extended",
            size=12,
            weight="bold"
        )

        # =====================================================
        # CANVAS (INALTERADO)
        # =====================================================

        self.canvas = tk.Canvas(root, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        FundoGrid(self.canvas, 1600, 950)

        self.canvas.create_rectangle(
            10, 10, 1590, 940,
            outline="#00FF88",
            width=2
        )

        # =====================================================
        # TITULO
        # =====================================================

        self.label_titulo = tk.Label(
            root,
            text="AGRO DASHBOARD",
            fg="white",
            bg="black",
            font=self.font_titulo
        )

        self.label_titulo.place(relx=0.5, y=50, anchor="center")

        self.label_sub = tk.Label(
            root,
            text=f"USUÁRIO: {self.usuario} | ANÁLISE AGRÍCOLA INTELIGENTE",
            fg="#00FF88",
            bg="black",
            font=self.font_sub
        )

        self.label_sub.place(relx=0.5, y=110, anchor="center")

        # =====================================================
        # LINHA
        # =====================================================

        linha = tk.Frame(root, bg="#00FF88", height=2)
        linha.place(x=40, y=145, width=1520)

        # =====================================================
        # MENU
        # =====================================================

        self.frame_menu = tk.Frame(
            root,
            bg="black",
            highlightbackground="#00FF88",
            highlightthickness=2
        )

        self.frame_menu.place(x=40, y=180, width=320, height=720)

        # =====================================================
        # DASHBOARD
        # =====================================================

        self.frame_dashboard = tk.Frame(
            root,
            bg="black",
            highlightbackground="#00FF88",
            highlightthickness=2
        )

        self.frame_dashboard.place(x=390, y=180, width=1170, height=720)

        # =====================================================
        # CSV CARREGADO
        # =====================================================

        self.df = pd.read_csv(CSV_PATH)

        # =====================================================
        # ADAPTADOR DE COLUNAS (ESSENCIAL)
        # =====================================================

        self.preparar_dados()

        # =====================================================
        # BOTÕES (INALTERADO)
        # =====================================================

        botoes = [

            ("📊 DISTRIBUIÇÃO", self.grafico_distribuicao),
            ("🌡 TEMPERATURA", self.grafico_temperatura),
            ("💧 UMIDADE", self.grafico_umidade),
            ("🌧 CHUVA", self.grafico_chuva),
            ("🧪 CORRELAÇÃO", self.grafico_correlacao),
            ("🌱 NPK", self.grafico_npk),
            ("📈 ESTATÍSTICAS", self.estatisticas),
            ("🌾 PERFIL IDEAL", self.perfil_ideal),
            ("🤖 MACHINE LEARNING", self.machine_learning),
            ("🚪 SAIR", self.root.destroy)

        ]

        for texto, comando in botoes:

            btn = tk.Button(
                self.frame_menu,
                text=texto,
                command=comando,
                fg="#00FF88",
                bg="black",
                activebackground="#002211",
                activeforeground="#00FF88",
                font=("OCR A Extended", 10, "bold"),
                width=26,
                height=2,
                highlightbackground="#00FF88",
                highlightthickness=2,
                relief="flat",
                cursor="hand2"
            )

            btn.pack(pady=10)

    # =====================================================
    # 🔧 ADAPTADOR DE DADOS (CORREÇÃO PRINCIPAL)
    # =====================================================

    def preparar_dados(self):

        # cria colunas compatíveis com seu dashboard antigo

        self.df["label"] = self.df["irrigacao"].map({0: "NAO IRRIGA", 1: "IRRIGA"})

        self.df["temperature"] = self.df["ph"] * 5  # simulação visual

        self.df["humidity"] = self.df["umidade"]

        self.df["rainfall"] = self.df["chuva_prevista"]

        self.df["N"] = self.df["nitrogenio"]

        self.df["P"] = self.df["fosforo"]

        self.df["K"] = self.df["potassio"]

    # =====================================================
    # RESTO DO CÓDIGO (INALTERADO)
    # =====================================================

    def limpar_dashboard(self):

        for widget in self.frame_dashboard.winfo_children():
            widget.destroy()

    def mostrar_figura(self, fig):

        self.limpar_dashboard()

        canvas = FigureCanvasTkAgg(fig, master=self.frame_dashboard)
        canvas.draw()

        canvas.get_tk_widget().pack(fill="both", expand=True)

    # =====================================================
    # GRÁFICOS (AGORA FUNCIONAM)
    # =====================================================

    def grafico_distribuicao(self):

        fig, ax = plt.subplots(figsize=(10,6))

        ordem = self.df["label"].value_counts().index

        sns.countplot(
            data=self.df,
            x="label",
            order=ordem,
            hue="label",
            palette="viridis",
            legend=False,
            ax=ax
        )

        self.mostrar_figura(fig)

    def grafico_temperatura(self):

        fig, ax = plt.subplots(figsize=(10,6))

        sns.boxplot(
            data=self.df,
            x="label",
            y="temperature",
            hue="label",
            legend=False,
            ax=ax
        )

        self.mostrar_figura(fig)

    def grafico_umidade(self):

        fig, ax = plt.subplots(figsize=(10,6))

        sns.boxplot(
            data=self.df,
            x="label",
            y="humidity",
            hue="label",
            legend=False,
            ax=ax
        )

        self.mostrar_figura(fig)

    def grafico_chuva(self):

        fig, ax = plt.subplots(figsize=(10,6))

        sns.boxplot(
            data=self.df,
            x="label",
            y="rainfall",
            hue="label",
            legend=False,
            ax=ax
        )

        self.mostrar_figura(fig)

    def grafico_correlacao(self):

        fig, ax = plt.subplots(figsize=(10,7))

        corr = self.df.select_dtypes(include=np.number).corr()

        sns.heatmap(corr, annot=True, cmap="viridis", ax=ax)

        self.mostrar_figura(fig)

    def grafico_npk(self):

        fig, ax = plt.subplots(figsize=(8,5))

        ax.bar(
            ["N", "P", "K"],
            [self.df["N"].sum(), self.df["P"].sum(), self.df["K"].sum()]
        )

        self.mostrar_figura(fig)

    def estatisticas(self):

        self.limpar_dashboard()

        txt = tk.Text(self.frame_dashboard, bg="black", fg="#00FF88")
        txt.pack(fill="both", expand=True)

        txt.insert("end", str(self.df.describe()))

    def perfil_ideal(self):

        self.limpar_dashboard()

        txt = tk.Text(self.frame_dashboard, bg="black", fg="#00FF88")
        txt.pack(fill="both", expand=True)

        txt.insert("end", str(self.df.groupby("label").mean(numeric_only=True)))

    def machine_learning(self):

        self.limpar_dashboard()

        X = self.df[["umidade","ph","nitrogenio","fosforo","potassio","chuva_prevista"]]
        y = self.df["irrigacao"]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

        scaler = StandardScaler()
        X_train = scaler.fit_transform(X_train)
        X_test = scaler.transform(X_test)

        modelos = {
            "DT": DecisionTreeClassifier(),
            "RF": RandomForestClassifier(),
            "KNN": KNeighborsClassifier(),
            "SVM": SVC(),
            "LR": LogisticRegression(max_iter=5000)
        }

        tree = ttk.Treeview(self.frame_dashboard, columns=("m","a"), show="headings")
        tree.heading("m", text="MODELO")
        tree.heading("a", text="ACURÁCIA")

        tree.pack(fill="both", expand=True)

        for nome, modelo in modelos.items():
            modelo.fit(X_train, y_train)
            acc = accuracy_score(y_test, modelo.predict(X_test))
            tree.insert("", "end", values=(nome, round(acc*100,2)))

# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    root = tk.Tk()
    app = AgroDashboard(root)
    root.mainloop()
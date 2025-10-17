import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

# Configurazione pagina
st.set_page_config(page_title="Pianificazione Produzione Sachet", layout="wide")

# Titolo
st.title("🏭 Sistema di Pianificazione Produzione Sachet")

# Sidebar per configurazioni
st.sidebar.header("⚙️ Configurazioni Sistema")

# Capacità macchine
st.sidebar.subheader("Capacità Macchine")
num_macchine = st.sidebar.number_input("Numero di macchine", min_value=1, max_value=10, value=2)
capacita_oraria = st.sidebar.number_input("Capacità per macchina (sachet/ora)", min_value=100, value=4500)

# Tempi di fermo
st.sidebar.subheader("Tempi di Fermo (minuti)")
tempo_pausa = st.sidebar.number_input("Pausa standard", min_value=0, value=30)
tempo_cambio_formato = st.sidebar.number_input("Cambio formato", min_value=0, value=45)
tempo_cambio_riferimento = st.sidebar.number_input("Cambio riferimento", min_value=0, value=20)

# Orari di lavoro
st.sidebar.subheader("Orari di Lavoro")
ora_inizio = st.sidebar.time_input("Inizio turno", value=datetime.strptime("08:00", "%H:%M").time())
ora_fine = st.sidebar.time_input("Fine turno", value=datetime.strptime("17:00", "%H:%M").time())

# Capacità linea insacchettamento
st.sidebar.subheader("Linea Insacchettamento Secondario")
capacita_insacchettamento = st.sidebar.number_input("Capacità (sachet/ora)", min_value=100, value=3000)

# Tab principale
tab1, tab2, tab3 = st.tabs(["📝 Nuovo Ordine", "📊 Piano Produzione", "📅 Gestione Festività"])

# TAB 1: Inserimento ordine
with tab1:
    st.header("Inserisci Ordine di Produzione")
    
    col1, col2 = st.columns(2)
    
    with col1:
        quantita_sachet = st.number_input("Quantità sachet da produrre", min_value=1, value=50000, step=1000)
        riferimento = st.text_input("Riferimento prodotto", value="PROD-001")
        formato = st.selectbox("Formato", ["Piccolo", "Medio", "Grande"])
        
    with col2:
        data_inizio = st.date_input("Data inizio prevista", value=datetime.now())
        richiede_cambio_formato = st.checkbox("Richiede cambio formato")
        richiede_cambio_riferimento = st.checkbox("Richiede cambio riferimento")
        usa_insacchettamento = st.checkbox("Usa linea insacchettamento secondario")
    
    note = st.text_area("Note aggiuntive", height=100)
    
    if st.button("🚀 Calcola Piano di Produzione", type="primary"):
        # Calcolo del piano
        st.success("✅ Piano di produzione generato!")
        
        # Calcolo ore necessarie
        capacita_totale = num_macchine * capacita_oraria
        ore_produzione_nette = quantita_sachet / capacita_totale
        
        # Aggiungi tempi di fermo
        tempo_fermo_totale = tempo_pausa
        if richiede_cambio_formato:
            tempo_fermo_totale += tempo_cambio_formato
        if richiede_cambio_riferimento:
            tempo_fermo_totale += tempo_cambio_riferimento
        
        ore_totali = ore_produzione_nette + (tempo_fermo_totale / 60)
        
        # Calcolo vincolo insacchettamento
        if usa_insacchettamento:
            ore_insacchettamento = quantita_sachet / capacita_insacchettamento
            if ore_insacchettamento > ore_produzione_nette:
                st.warning(f"⚠️ La linea di insacchettamento è il collo di bottiglia! Tempo necessario: {ore_insacchettamento:.2f} ore")
                ore_produzione_nette = ore_insacchettamento
                ore_totali = ore_insacchettamento + (tempo_fermo_totale / 60)
        
        # Calcolo date
        ore_giornaliere = (datetime.combine(datetime.today(), ora_fine) - 
                          datetime.combine(datetime.today(), ora_inizio)).seconds / 3600
        giorni_necessari = ore_totali / ore_giornaliere
        
        data_fine = data_inizio + timedelta(days=int(giorni_necessari) + 1)
        
        # Salva in session state
        if 'ordini' not in st.session_state:
            st.session_state.ordini = []
        
        ordine = {
            'riferimento': riferimento,
            'quantita': quantita_sachet,
            'formato': formato,
            'data_inizio': data_inizio,
            'data_fine': data_fine,
            'ore_produzione': ore_produzione_nette,
            'ore_totali': ore_totali,
            'giorni': giorni_necessari,
            'cambio_formato': richiede_cambio_formato,
            'cambio_riferimento': richiede_cambio_riferimento,
            'insacchettamento': usa_insacchettamento,
            'note': note
        }
        
        st.session_state.ordini.append(ordine)
        
        # Mostra risultati
        st.subheader("📈 Risultati Pianificazione")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Ore Produzione Nette", f"{ore_produzione_nette:.2f} h")
        with col2:
            st.metric("Ore Totali", f"{ore_totali:.2f} h")
        with col3:
            st.metric("Giorni Necessari", f"{giorni_necessari:.1f}")
        with col4:
            st.metric("Data Fine Stimata", data_fine.strftime("%d/%m/%Y"))
        
        # Timeline
        st.subheader("⏱️ Timeline Dettagliata")
        
        timeline_data = []
        tempo_attuale = datetime.combine(data_inizio, ora_inizio)
        
        if richiede_cambio_formato:
            timeline_data.append({
                'Attività': 'Cambio Formato',
                'Inizio': tempo_attuale,
                'Fine': tempo_attuale + timedelta(minutes=tempo_cambio_formato),
                'Durata': f"{tempo_cambio_formato} min"
            })
            tempo_attuale += timedelta(minutes=tempo_cambio_formato)
        
        if richiede_cambio_riferimento:
            timeline_data.append({
                'Attività': 'Cambio Riferimento',
                'Inizio': tempo_attuale,
                'Fine': tempo_attuale + timedelta(minutes=tempo_cambio_riferimento),
                'Durata': f"{tempo_cambio_riferimento} min"
            })
            tempo_attuale += timedelta(minutes=tempo_cambio_riferimento)
        
        timeline_data.append({
            'Attività': 'Produzione',
            'Inizio': tempo_attuale,
            'Fine': tempo_attuale + timedelta(hours=ore_produzione_nette),
            'Durata': f"{ore_produzione_nette:.2f} h"
        })
        tempo_attuale += timedelta(hours=ore_produzione_nette)
        
        timeline_data.append({
            'Attività': 'Pausa',
            'Inizio': tempo_attuale,
            'Fine': tempo_attuale + timedelta(minutes=tempo_pausa),
            'Durata': f"{tempo_pausa} min"
        })
        
        df_timeline = pd.DataFrame(timeline_data)
        st.dataframe(df_timeline, use_container_width=True)
        
        # Grafico Gantt
        fig = px.timeline(df_timeline, x_start="Inizio", x_end="Fine", y="Attività", 
                         color="Attività", title="Diagramma di Gantt - Piano Produzione")
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig, use_container_width=True)

# TAB 2: Piano produzione completo
with tab2:
    st.header("Piano di Produzione Completo")
    
    if 'ordini' in st.session_state and len(st.session_state.ordini) > 0:
        # Mostra tabella ordini
        df_ordini = pd.DataFrame(st.session_state.ordini)
        st.dataframe(df_ordini, use_container_width=True)
        
        # Statistiche
        st.subheader("📊 Statistiche Produzione")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            totale_sachet = df_ordini['quantita'].sum()
            st.metric("Totale Sachet", f"{totale_sachet:,}")
        
        with col2:
            totale_ore = df_ordini['ore_totali'].sum()
            st.metric("Totale Ore", f"{totale_ore:.1f} h")
        
        with col3:
            num_ordini = len(df_ordini)
            st.metric("Numero Ordini", num_ordini)
        
        # Grafico distribuzione per formato
        fig_formato = px.pie(df_ordini, names='formato', values='quantita', 
                            title='Distribuzione Produzione per Formato')
        st.plotly_chart(fig_formato, use_container_width=True)
        
        if st.button("🗑️ Cancella tutti gli ordini"):
            st.session_state.ordini = []
            st.rerun()
    else:
        st.info("ℹ️ Nessun ordine inserito. Vai alla tab 'Nuovo Ordine' per iniziare.")

# TAB 3: Gestione festività
with tab3:
    st.header("Gestione Festività e Chiusure")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("➕ Aggiungi Festività")
        data_festivita = st.date_input("Data", value=datetime.now())
        nome_festivita = st.text_input("Nome festività", value="")
        
        if st.button("Aggiungi"):
            if 'festivita' not in st.session_state:
                st.session_state.festivita = []
            
            st.session_state.festivita.append({
                'data': data_festivita,
                'nome': nome_festivita
            })
            st.success(f"✅ Festività '{nome_festivita}' aggiunta!")
    
    with col2:
        st.subheader("📅 Festività Registrate")
        if 'festivita' in st.session_state and len(st.session_state.festivita) > 0:
            df_festivita = pd.DataFrame(st.session_state.festivita)
            st.dataframe(df_festivita, use_container_width=True)
            
            if st.button("🗑️ Cancella tutte le festività"):
                st.session_state.festivita = []
                st.rerun()
        else:
            st.info("Nessuna festività registrata")

# Footer
st.divider()
col1, col2, col3 = st.columns(3)
with col1:
    st.caption("🏭 Sistema di Pianificazione Produzione Sachet v1.0")
with col2:
    if st.button("💾 Scarica Codice Sorgente"):
        st.info("Per scaricare il codice, copia il contenuto dall'artifact qui a destra →")
with col3:
    st.caption("Sviluppato con Streamlit")

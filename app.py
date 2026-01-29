import streamlit as st
import PyPDF2
import time

# --- CONFIGURAZIONE ---
st.set_page_config(page_title="AI Talent Matcher Pro", page_icon="🧬", layout="wide")

# CSS: Design Dark Grey e Layout Comparativo
st.markdown("""
    <style>
    .main { background-color: #121212; }
    .result-card {
        background-color: #2e2e2e;
        color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        border-top: 5px solid #00ff88;
        box-shadow: 0 8px 16px rgba(0,0,0,0.4);
        height: 100%;
    }
    .affinity-header {
        background-color: #00ff88;
        color: #000;
        padding: 5px 15px;
        border-radius: 20px;
        font-weight: bold;
        display: inline-block;
        margin-bottom: 10px;
    }
    .skill-tag {
        background-color: #444;
        color: #00ff88;
        padding: 3px 10px;
        border-radius: 10px;
        margin: 2px;
        display: inline-block;
        border: 1px solid #00ff88;
        font-size: 0.75em;
    }
    .comparison-box {
        background-color: #1e1e1e;
        border: 1px dashed #00ff88;
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- FUNZIONI TECNICHE ---
def extract_text_from_pdf(uploaded_file):
    try:
        pdf_reader = PyPDF2.PdfReader(uploaded_file)
        return "".join([page.extract_text() for page in pdf_reader.pages])
    except: return ""

def calculate_affinity(expert, query):
    query_words = set(query.lower().split())
    expert_content = (expert['nome'] + " " + " ".join(expert['skills']) + " " + expert['full_text']).lower()
    matches = sum(1 for word in query_words if word in expert_content)
    if matches == 0: return 0
    return min(98, 30 + (matches * 20))

def ai_parser_mock(text, filename):
    t = text.lower()
    nome_f = filename.replace(".pdf", "").replace("_", " ").title()
    # Logica di simulazione per diversificare i profili
    if "elena" in t: return {"nome": "Elena Rossi", "sede": "Milano", "skills": ["Polimeri", "Sintesi Chimica", "R&D"], "full_text": text}
    if "marco" in t: return {"nome": "Marco Verri", "sede": "Milano", "skills": ["Polimeri", "Brevetti", "Compliance"], "full_text": text}
    if "chen" in t: return {"nome": "David Chen", "sede": "Singapore", "skills": ["AI", "Python", "Drug Discovery"], "full_text": text}
    return {"nome": nome_f, "sede": "Sede Globale", "skills": ["Skill rilevata"], "full_text": text}

# Inizializzazione Database
if 'database' not in st.session_state:
    st.session_state.database = []

# --- INTERFACCIA ---
st.title("🔬 AI Human Capital - Expert Finder Intelligente")

tab1, tab2 = st.tabs(["📤 Ingestion Batch (PDF)", "🔍 Expert Finder & Comparison"])

# --- TAB 1: CARICAMENTO DI MASSA ---
with tab1:
    st.subheader("Caricamento Multiplo Curriculum")
    files = st.file_uploader("Trascina qui i PDF aziendali", type="pdf", accept_multiple_files=True)
    if st.button("🚀 Avvia Mappatura Globale") and files:
        progress = st.progress(0)
        for i, f in enumerate(files):
            text = extract_text_from_pdf(f)
            st.session_state.database.append(ai_parser_mock(text, f.name))
            progress.progress((i + 1) / len(files))
        st.success(f"Database aggiornato: {len(files)} nuovi profili mappati.")

# --- TAB 2: RICERCA E COMPARAZIONE ---
with tab2:
    st.subheader("Trova e Compara i Migliori Talenti")
    query = st.text_input("Inserisci le competenze cercate (es: 'Polimeri'):")

    if query:
        # 1. Calcolo Score
        scored = []
        for ex in st.session_state.database:
            score = calculate_affinity(ex, query)
            if score > 0: scored.append({**ex, "affinity": score})
        
        # 2. Ordinamento
        scored = sorted(scored, key=lambda x: x['affinity'], reverse=True)

        if scored:
            max_score = scored[0]['affinity']
            top_matches = [e for e in scored if e['affinity'] == max_score]

            # 3. LOGICA DI COMPARAZIONE
            if len(top_matches) > 1:
                st.markdown(f"""
                <div class="comparison-box">
                    <h3 style='color: #00ff88; margin:0;'>📢 Rilevato Pareggio di Competenze!</h3>
                    <p>Ci sono <b>{len(top_matches)} persone</b> con la stessa affinità massima ({max_score}%). 
                    Compara le loro skill specifiche qui sotto per decidere chi coinvolgere nel progetto.</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Visualizzazione a Colonne per il confronto
                cols = st.columns(len(top_matches))
                for idx, match in enumerate(top_matches):
                    with cols[idx]:
                        st.markdown(f"""
                        <div class="result-card">
                            <div class="affinity-header">{match['affinity']}% Match</div>
                            <h3 style='margin:0;'>👤 {match['nome']}</h3>
                            <p style='color: #00ff88; font-size: 0.9em;'>Sede: {match['sede']}</p>
                            <hr style='border-top: 1px solid #555;'>
                            <p><b>Expertise Specifica:</b></p>
                            {' '.join([f'<span class="skill-tag">{s}</span>' for s in match['skills']])}
                        </div>
                        """, unsafe_allow_html=True)
            
            else:
                # Singolo Miglior Risultato
                best = top_matches[0]
                st.markdown(f"""
                <div class="result-card" style='max-width: 500px;'>
                    <div class="affinity-header">{best['affinity']}% Match</div>
                    <h2>👤 {best['nome']}</h2>
                    <p style='color: #00ff88;'><b>Miglior profilo unico trovato</b></p>
                    <p>Sede: {best['sede']}</p>
                    <hr style='border-top: 1px solid #555;'>
                    {' '.join([f'<span class="skill-tag">{s}</span>' for s in best['skills']])}
                </div>
                """, unsafe_allow_html=True)

            # Altri risultati con affinità minore
            other_results = [e for e in scored if e['affinity'] < max_score]
            if other_results:
                with st.expander("Visualizza profili con affinità secondaria"):
                    for o in other_results:
                        st.write(f"**{o['nome']}** ({o['sede']}) - Score: {o['affinity']}%")
        else:
            st.error("Nessun esperto trovato per questa ricerca.")
import streamlit as st
import requests
import html
import os
import time
import design

# --- CONFIGURATION ---
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
API_TIMEOUT = int(os.getenv("API_TIMEOUT", "30"))
APP_TITLE = os.getenv("APP_TITLE", "StoryTeller AI")

st.set_page_config(page_title=APP_TITLE, layout="wide", initial_sidebar_state="expanded")

st.html(design.MODERN_CSS)

# --- CONNECTION MANAGEMENT ---
def check_connection():
    """Check if backend is accessible"""
    try:
        endpoints = ["/health", "/", "/auth/login"]
        for endpoint in endpoints:
            try:
                response = requests.get(f"{API_BASE_URL}{endpoint}", timeout=5)
                return True
            except:
                continue
        return False
    except:
        return False

def get_connection_status():
    """Get current connection status with retry logic"""
    max_retries = 3
    for attempt in range(max_retries):
        if check_connection():
            return True, "Connected"
        if attempt < max_retries - 1:
            time.sleep(1)
    return False, "Disconnected"

# --- API HELPERS ---
def api_post(endpoint, data, error_context="API request"):
    max_retries = 2
    for attempt in range(max_retries):
        try:
            if not check_connection():
                if attempt == max_retries - 1:
                    st.error(f"Cannot connect to server. Please check if the backend is running at {API_BASE_URL}")
                else:
                    time.sleep(1)
                    continue
            res = requests.post(f"{API_BASE_URL}{endpoint}", json=data, timeout=API_TIMEOUT)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.Timeout:
            if attempt == max_retries - 1:
                st.error(f"{error_context} timed out. Please try again.")
            else:
                time.sleep(1)
                continue
        except requests.exceptions.ConnectionError:
            if attempt == max_retries - 1:
                st.error(f"Cannot connect to server. Please check if the backend is running at {API_BASE_URL}")
            else:
                time.sleep(1)
                continue
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                st.error("Authentication failed. Please check your credentials")
            elif e.response.status_code == 403:
                st.error("Access denied. You don't have permission for this action")
            elif e.response.status_code == 404:
                st.error("Resource not found. Please try again")
            elif e.response.status_code == 500:
                st.error("Server error. Please try again later")
            else:
                st.error(f"{error_context} failed: {e}")
            return None
        except requests.exceptions.RequestException as e:
            if attempt == max_retries - 1:
                st.error(f"{error_context} failed: {e}")
            else:
                time.sleep(1)
                continue
    return None

def api_get(endpoint, params=None, error_context="API request"):
    max_retries = 2
    for attempt in range(max_retries):
        try:
            if not check_connection():
                if attempt == max_retries - 1:
                    st.error(f"Cannot connect to server. Please check if the backend is running at {API_BASE_URL}")
                else:
                    time.sleep(1)
                    continue
            res = requests.get(f"{API_BASE_URL}{endpoint}", params=params, timeout=API_TIMEOUT)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.Timeout:
            if attempt == max_retries - 1:
                st.error(f"{error_context} timed out. Please try again.")
            else:
                time.sleep(1)
                continue
        except requests.exceptions.ConnectionError:
            if attempt == max_retries - 1:
                st.error(f"Cannot connect to server. Please check if the backend is running at {API_BASE_URL}")
            else:
                st.error(f"Cannot connect to server. Please check if the backend is running at {API_BASE_URL}")
                continue
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                st.error("Authentication failed. Please check your credentials")
            elif e.response.status_code == 403:
                st.error("Access denied. You don't have permission for this action")
            elif e.response.status_code == 404:
                st.error("Resource not found. Please try again")
            elif e.response.status_code == 500:
                st.error("Server error. Please try again later")
            else:
                st.error(f"{error_context} failed: {e}")
            return None
        except requests.exceptions.RequestException as e:
            if attempt == max_retries - 1:
                st.error(f"{error_context} failed: {e}")
            else:
                time.sleep(1)
                continue
    return None

# --- SECURITY HELPERS ---
def escape_html(text):
    if text is None:
        return ""
    return html.escape(str(text))

# --- SESSION STATE ---
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "user" not in st.session_state:
    st.session_state.user = None
if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "language" not in st.session_state:
    st.session_state.language = "English"
if "form_submit_count" not in st.session_state:
    st.session_state.form_submit_count = 0

# New UI State
if "story_tone" not in st.session_state:
    st.session_state.story_tone = "Whimsical"
if "creativity_level" not in st.session_state:
    st.session_state.creativity_level = 5
if "selected_model" not in st.session_state:
    st.session_state.selected_model = "The Dreamer"

# --- CONNECTION STATUS INDICATOR ---
def render_connection_status(show_warning=True):
    is_connected, status_text = get_connection_status()
    col1, col2 = st.columns([3, 1])
    with col1:
        st.html(design.render_connection_status(status_text, is_connected))
    with col2:
        if st.button("🔄", key="refresh_connection"):
            st.rerun()
    if not is_connected and show_warning:
        st.warning(f"⚠️ Backend server may not be running at {API_BASE_URL}")
        st.caption("Try starting your backend server or check the connection")
    return is_connected

# --- AUTHENTICATION PAGE ---
def auth_page():
    st.html('<div class="auth-center-container">')
    st.html(design.render_hero("📚 StoryTeller AI", "Create magical stories with the power of artificial intelligence"))

    tab1, tab2, tab3 = st.tabs(["Login", "Register", "Admin"])
    with tab1:
        with st.form("login_form"):
            st.subheader("Welcome Back")
            st.write("Login to continue your storytelling journey")
            email = st.text_input("Email", placeholder="your@email.com")
            password = st.text_input("Password", type="password", placeholder="••••••••")
            if st.form_submit_button("Login"):
                user = api_post("/auth/login", {"email": email, "password": password}, error_context="Login")
                if user:
                    st.session_state.authenticated = True
                    st.session_state.user = user
                    st.session_state.form_submit_count += 1
                    st.rerun()
                else:
                    st.error("Invalid credentials")
    with tab2:
        with st.form("register_form"):
            st.subheader("Create Account")
            st.write("Join our community of storytellers")
            name = st.text_input("Full Name", placeholder="John Doe")
            reg_email = st.text_input("Email", placeholder="your@email.com")
            reg_pass = st.text_input("Password", type="password", placeholder="••••••••")
            if st.form_submit_button("Create Account"):
                res = api_post("/auth/register", {"name": name, "email": reg_email, "password": reg_pass}, error_context="Registration")
                if res:
                    st.success("Account created! Please login to continue.")
                    st.session_state.form_submit_count += 1
                else:
                    st.error("Registration failed")
    with tab3:
        with st.form("admin_login_form"):
            st.subheader("Admin Portal")
            st.write("Access the admin dashboard")
            admin_email = st.text_input("Admin Email", placeholder="admin@storyteller.ai")
            admin_pass = st.text_input("Password", type="password", placeholder="••••••••")
            if st.form_submit_button("Access Dashboard"):
                user = api_post("/auth/login", {"email": admin_email, "password": password}, error_context="Admin login")
                if user:
                    if user.get("role") == "admin":
                        st.session_state.authenticated = True
                        st.session_state.user = user
                        st.session_state.form_submit_count += 1
                        st.rerun()
                    else:
                        st.error("Admin access denied")
                else:
                    st.error("Invalid credentials")
    st.html('</div>')

# --- MAIN USER APP ---
def user_app():
    user = st.session_state.user

    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👋 {escape_html(user['name'])}")
        st.caption(f"{user['role'].capitalize()}")
        st.divider()

        if st.button("➕ New Story", use_container_width=True):
            st.session_state.current_chat_id = None
            st.session_state.chat_history = []
            st.rerun()

        st.markdown("### 📖 Your Stories")
        stories = api_get("/stories", params={"user_id": user['id']}, error_context="Loading stories") or []

        if stories:
            for s in stories:
                # Styled archive buttons
                if st.button(s['title'], key=f"story_{s['id']}", use_container_width=True):
                    with st.spinner("Loading story..."):
                        st.session_state.current_chat_id = s['id']
                        story_detail = api_get(f"/stories/{s['id']}", error_context="Loading story details")
                        if story_detail and 'messages' in story_detail:
                            st.session_state.chat_history = story_detail['messages']
                        else:
                            st.session_state.chat_history = []
                    st.rerun()
        else:
            st.info("No stories yet. Create your first story!")

        st.divider()
        st.markdown("### ⚙️ Story Settings")
        st.session_state.language = st.selectbox("Language", ["English", "Hindi", "Spanish", "French", "German"],
                                                   index=["English", "Hindi", "Spanish", "French", "German"].index(st.session_state.language))

        # New UI controls (session state only for now)
        st.session_state.story_tone = st.selectbox("Story Tone", ["Whimsical", "Dark", "Epic", "Satirical", "Poetic"],
                                                   index=["Whimsical", "Dark", "Epic", "Satirical", "Poetic"].index(st.session_state.story_tone))
        st.session_state.creativity_level = st.select_slider("Plot Twist Intensity", options=list(range(1, 11)),
                                                             value=st.session_state.creativity_level)
        st.session_state.selected_model = st.selectbox("Narrator Persona", ["The Dreamer", "The Historian", "The Poet", "The Oracle"])

        st.divider()
        if st.button("🚪 Logout", use_container_width=True):
            with st.spinner("Logging out..."):
                st.session_state.authenticated = False
                st.session_state.user = None
                st.rerun()

    # Main Content
    if st.session_state.current_chat_id is None:
        # Modern Empty State / Story Hub
        st.html(design.render_hero("✨ Create Your Story", "Describe your story idea and let AI bring it to life"))

        # Prompt Starter Chips
        st.markdown("#### ✨ Story Seeds")
        cols = st.columns(3)
        seeds = [
            "A noir mystery set in a steampunk city",
            "A whimsical tale about a cloud that can't rain",
            "An epic journey to the center of a crystal planet",
            "A ghost who just wants to learn how to bake",
            "A secret society of librarians guarding forbidden books",
            "A dialogue between the Sun and the Moon"
        ]
        for i, seed in enumerate(seeds):
            with cols[i % 3]:
                if st.button(seed, key=f"seed_{i}", use_container_width=True):
                    # Use a temporary prompt state to pre-fill the chat input
                    # Streamlit's st.chat_input doesn't support pre-filling, so {
                    # simulation is required here
                    with st.spinner("Creating your story..."):
                        res = api_post("/stories/generate", {
                            "prompt": seed,
                            "language": st.session_state.language,
                            "user_id": user['id']
                        }, error_context="Story generation")
                        if res:
                            st.session_state.current_chat_id = res['id']
                            st.rerun()
                        else:
                            st.error("Failed to generate story")

        st.divider()
        prompt = st.chat_input("What story would you like to create today?")
        if prompt:
            with st.spinner("Creating your story..."):
                res = api_post("/stories/generate", {
                    "prompt": prompt,
                    "language": st.session_state.language,
                    "user_id": user['id']
                }, error_context="Story generation")
                if res:
                    st.session_state.current_chat_id = res['id']
                    st.rerun()
                else:
                    st.error("Failed to generate story")
    else:
        # Story View
        chat_id = st.session_state.current_chat_id
        story_data = api_get(f"/stories/{chat_id}", error_context="Loading story")

        if story_data:
            # Load chat history if not already loaded
            if not st.session_state.chat_history and 'messages' in story_data:
                st.session_state.chat_history = story_data['messages']

            # Render Story with new design
            st.html(design.render_story_container(
                story_data['title'],
                story_data['story'].replace('\\n', '<br>').replace('\n', '<br>'),
                story_data['moral']
            ))

            st.divider()
            st.markdown("## 💬 Chat about this story")

            # Chat History
            for msg in st.session_state.chat_history:
                role = msg['role']
                content = msg['content']
                st.html(design.render_chat_message(role, escape_html(content)))

            # Chat Input
            if question := st.chat_input("Ask about this story..."):
                # Immediate visual feedback
                st.html(design.render_chat_message("user", escape_html(question)))
                st.session_state.chat_history.append({"role": "user", "content": question})

                with st.status("✨ Weaving your answer...", expanded=True) as status:
                    res = api_post(f"/stories/{chat_id}/chat", {"question": question, "user_id": user['id']}, error_context="Chat request")
                    if res:
                        answer = res['answer']
                        st.html(design.render_chat_message("assistant", escape_html(answer)))
                        st.session_state.chat_history.append({"role": "assistant", "content": answer})
                        # Save chat history to API
                        api_post(f"/stories/{chat_id}/messages", {"messages": st.session_state.chat_history}, error_context="Saving chat history")
                        status.update(label="Answer complete!", state="complete", expanded=False)
                    else:
                        st.error("Failed to get an answer")
                        status.update(label="Error occurred", state="error")


def auth_page():
    st.html('<div class="auth-center-container">')
    st.html(design.render_hero("📚 StoryTeller AI", "Create magical stories with the power of artificial intelligence"))

    tab1, tab2, tab3 = st.tabs(["Login", "Register", "Admin"])
    with tab1:
        with st.form("login_form"):
            st.subheader("Welcome Back")
            st.write("Login to continue your storytelling journey")
            email = st.text_input("Email", placeholder="your@email.com")
            password = st.text_input("Password", type="password", placeholder="••••••••")
            if st.form_submit_button("Login"):
                user = api_post("/auth/login", {"email": email, "password": password}, error_context="Login")
                if user:
                    st.session_state.authenticated = True
                    st.session_state.user = user
                    st.session_state.form_submit_count += 1
                    st.rerun()
                else:
                    st.error("Invalid credentials")
    with tab2:
        with st.form("register_form"):
            st.subheader("Create Account")
            st.write("Join our community of storytellers")
            name = st.text_input("Full Name", placeholder="John Doe")
            reg_email = st.text_input("Email", placeholder="your@email.com")
            reg_pass = st.text_input("Password", type="password", placeholder="••••••••")
            if st.form_submit_button("Create Account"):
                res = api_post("/auth/register", {"name": name, "email": reg_email, "password": reg_pass}, error_context="Registration")
                if res:
                    st.success("Account created! Please login to continue.")
                    st.session_state.form_submit_count += 1
                else:
                    st.error("Registration failed")
    with tab3:
        with st.form("admin_login_form"):
            st.subheader("Admin Portal")
            st.write("Access the admin dashboard")
            admin_email = st.text_input("Admin Email", value="admin@storyteller.ai")
            admin_pass = st.text_input("Password", type="password", value="admin123")
            if st.form_submit_button("Access Dashboard"):
                user = api_post("/auth/login", {"email": admin_email, "password": admin_pass}, error_context="Admin login")
                if user:
                    if user.get("role") == "admin":
                        st.session_state.authenticated = True
                        st.session_state.user = user
                        st.session_state.form_submit_count += 1
                        st.rerun()
                    else:
                        st.error("Admin access denied")
                else:
                    st.error("Invalid credentials")
    st.html('</div>')
    
# --- ADMIN APP ---
def admin_app():
    if st.session_state.user.get('role') != 'admin':
        st.error("Access denied. Admin privileges required.")
        return

    st.markdown("# 🔐 Admin Dashboard")
    btn = st.button("🚪 Logout")
    if btn:
        with st.spinner("Logging out..."):
                        st.session_state.authenticated = False
                        st.session_state.user = None
                        st.rerun()
        return auth_page()  
    st.divider()

    users = api_get("/admin/users", error_context="Loading users") or []
    if not users:
        st.info("No users found")
        return

    user_list = [f"{u['name']} ({u['email']})" for u in users]
    if selected_user_str := st.selectbox("Select User to View", user_list):
        email = selected_user_str.split('(')[-1].strip(')')
        user_id = next(u['id'] for u in users if u['email'] == email)
        with st.spinner("Loading user history..."):
            history = api_get(f"/admin/users/{user_id}/history", error_context="Loading users history") or []
        if history:
            for h in history:
                with st.expander(f"📖 {escape_html(h['title'])} - {escape_html(h['created_at'])}"):
                    st.markdown(f"**🌟 Moral:** {escape_html(h['moral'])}")
                    st.markdown(f"**📝 Story:**\n{escape_html(h['story'])}")
                    st.divider()
                    st.markdown(f"**💬 Conversation:**\n")
                    for m in h['messages']:
                        role_label = m['role'].capitalize() if m['role'] else "Unknown"
                        st.markdown(f"**{escape_html(role_label)}:** {escape_html(m['content'])}")
        else:
            st.info("No stories found for this user")
    else:
        st.info("No users found")

if not st.session_state.authenticated:
    auth_page()
else:
    if st.session_state.user['role'] == 'admin':
        admin_app()
    else:
        user_app()

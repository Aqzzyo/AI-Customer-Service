import streamlit as st
from agent.react_agent import ReactAgent
from utils.chat_history import load_chat_history, save_chat_history, clear_chat_history


def init_session_state():
    if "agent" not in st.session_state:
        st.session_state.agent = ReactAgent()
    if "messages" not in st.session_state:
        st.session_state.messages = load_chat_history()


def display_chat_history():
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])


def main():
    st.title("智扫通机器人智能客服")
    st.divider()

    init_session_state()
    display_chat_history()

    if prompt := st.chat_input("请输入您的问题..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            stream_container = st.empty()
            full_response = ""
            messages_for_agent = [
                {"role": msg["role"], "content": msg["content"]}
                for msg in st.session_state.messages
            ]
            
            for delta in st.session_state.agent.execute_stream(messages_for_agent):
                full_response += delta
                stream_container.write(full_response)
            
            stream_container.write(full_response)

        st.session_state.messages.append({"role": "assistant", "content": full_response})
        save_chat_history(st.session_state.messages)

    if st.sidebar.button("清空对话历史"):
        clear_chat_history()
        st.session_state.messages = []
        st.rerun()


if __name__ == "__main__":
    main()
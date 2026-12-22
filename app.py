        st.session_state.messages.append({"role": "assistant", "content": answer})

    except Exception as error:
        st.session_state.messages.append(
            {"role": "assistant", "content": f"Unable to generate an answer: {error}"}
        )


# ---------------------------------------------------------
# CHAT HISTORY
# ---------------------------------------------------------
if st.session_state.messages:
    st.markdown('<div class="section-title">Conversation</div>', unsafe_allow_html=True)
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown(
    """
    <div style="
        margin-top:55px;
        padding:20px 0;
        border-top:1px solid rgba(210,145,255,.18);
        text-align:center;
        color:#bdaacd;
        font-size:12px;">
        Odoo 20.0 Documentation Assistant<br>
        Built with Retrieval Augmented Generation
    </div>
    """,
    unsafe_allow_html=True,
)

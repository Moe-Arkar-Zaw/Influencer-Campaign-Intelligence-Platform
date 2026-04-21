import streamlit as st
import pandas as pd
from snowpark.ai.cortex_agent import CortexAgent


def render_nl_query_panel() -> None:
    st.subheader("Ask the AI Analyst")
    st.caption("Natural language interface powered by Cortex Search + Cortex Analyst + AI_COMPLETE")

    examples = [
        "Which platform had the highest ROI last quarter?",
        "Top 5 micro-influencers in the Fashion niche by engagement rate",
        "Compare TikTok vs Instagram conversion rates in 2024",
        "Which campaigns underperformed and why?",
    ]
    selected = st.selectbox("Try an example question", [""] + examples)
    user_q = st.text_input(
        "Or type your own question",
        value=selected,
        placeholder="e.g. Best performing influencers in fitness last 6 months",
    )

    if st.button("Analyse", type="primary") and user_q:
        with st.spinner("Running Cortex Agent pipeline..."):
            agent = CortexAgent()
            result = agent.answer(user_q)
            agent.close()

        st.markdown("#### AI Insight")
        st.info(result.narrative)

        col1, col2 = st.columns(2)
        with col1:
            if result.generated_sql:
                with st.expander("Generated SQL (Cortex Analyst)"):
                    st.code(result.generated_sql, language="sql")
        with col2:
            if result.search_hits:
                with st.expander(f"Semantic context ({len(result.search_hits)} hits)"):
                    for h in result.search_hits:
                        st.markdown(f"- {h.get('search_text','')[:120]}...")

        if result.sql_results and "_error" not in result.sql_results[0]:
            st.markdown("#### Query results")
            st.dataframe(pd.DataFrame(result.sql_results), use_container_width=True)

        if result.error:
            st.error(f"Agent error: {result.error}")
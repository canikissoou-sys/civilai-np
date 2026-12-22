k=st.columns(4); k[0].metric("Projects",len(projects)); k[1].metric("Portfolio budget",money(pbudget)); k[2].metric("BOQ total",money(btotal)); k[3].metric("Expenses",money(etotal))
    k=st.columns(4); k[0].metric("Open risks / issues",sum(1 for x in st.session_state.risk_register if x.get("Status")!="Closed")); k[1].metric("Open RFIs",sum(1 for x in st.session_state.rfi_register if x.get("Status") not in ["Closed","Responded"])); k[2].metric("Change orders",len(variations)); k[3].metric("Daily site records",len(diaries))
    if not projects.empty: st.markdown("#### Project portfolio"); st.dataframe(projects,use_container_width=True,hide_index=True)
    if not risks.empty: st.markdown("#### Risk summary"); st.dataframe(risks,use_container_width=True,hide_index=True)
    if not diaries.empty: st.markdown("#### Recent site diary"); st.dataframe(diaries.tail(10),use_container_width=True,hide_index=True)
    st.info("Financial indicators are summaries of recorded data only. They are not certified valuations, forecasts or contractual payment certificates.")

# Save the complete workspace to Supabase on each app run. RLS enforces company membership.
try:
    workspace_payload = {k: st.session_state.get(k) for k in workspace_keys}
    supabase.table("civilai_workspaces").upsert({
        "company_id": st.session_state.civilai_company_id,
        "workspace_data": workspace_payload,
        "updated_by": user_id,
        "updated_at": datetime.utcnow().isoformat()
    }, on_conflict="company_id").execute()
    st.session_state.cloud_save_status = "Saved to cloud"
except Exception as cloud_exc:
    st.session_state.cloud_save_status = f"Cloud save issue: {cloud_exc}"
    st.warning(f"Your current changes may not have reached the cloud. Please check your connection and database policies. Details: {cloud_exc}")

# ----------------------------- FOOTER / DATA -----------------------------
st.markdown("---")
st.caption("CivilAI Nepal Professional Edition — Combined Phase 5C + 5D + 6 • Department-based construction platform • Supabase cloud workspace enabled • Preliminary engineering and project-management support. Verify all rates, quantities, designs and statutory requirements with qualified professionals and the relevant Nepal authority.")
with st.sidebar.expander("Workspace data"):
    st.caption('Workspace data is synchronized with your selected Supabase company workspace. Keep downloading backups periodically.')
    export={k:st.session_state[k] for k in ["projects","boq","expenses","quotes","company","rates","schedule","drawings","drawing_measurements","water_items","drain_items","building_items","irrigation_items","workforce","equipment","procurement","quality_logs","safety_logs","tender_records","risk_register","rfi_register","variation_orders","document_register","daily_site_diary","engineering_calculations"]}
    st.download_button("Download workspace backup (JSON)",json.dumps(export,indent=2,default=str),"civilai_workspace_backup.json","application/json")
    uploaded=st.file_uploader("Restore workspace backup",type=["json"])
    if uploaded is not None and st.button("Restore backup"):
        try:
            data=json.load(uploaded)
            for k in export:
                if k in data: st.session_state[k]=data[k]
            st.success("Workspace restored for this session."); st.rerun()
        except Exception as e: st.error(f"Invalid backup file: {e}")

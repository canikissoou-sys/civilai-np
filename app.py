
# ----------------------------- 11 EXPENSE MANAGEMENT -----------------------------
elif page=="Expense Management":
    section("Expense Management","Record actual project expenditure.")
    with st.form("expense_form"):
        desc=st.text_input("Expense description"); category=st.selectbox("Category",["Material","Labour","Equipment","Transport","Administration","Other"]); amount=st.number_input("Amount (NPR)",min_value=0.0); paid_to=st.text_input("Paid to / Supplier"); edate=st.date_input("Date",date.today())
        if st.form_submit_button("Record Expense"):
            if desc.strip(): st.session_state.expenses.append({"Date":str(edate),"Description":desc,"Category":category,"Paid to":paid_to,"Amount":amount})
    if st.session_state.expenses:
        edf=pd.DataFrame(st.session_state.expenses); st.dataframe(edf,use_container_width=True,hide_index=True); st.metric("Total Expenses",money(edf["Amount"].sum())); df_download(edf,"expenses.csv")

# ----------------------------- 12 COMPANY SETTINGS -----------------------------
elif page=="Company Settings":
    section("Company Settings","Company information used in generated reports.")
    with st.form("company_form"):
        name=st.text_input("Company / Consultant name",st.session_state.company.get("name","")); address=st.text_area("Address",st.session_state.company.get("address","")); phone=st.text_input("Phone",st.session_state.company.get("phone","")); email=st.text_input("Email",st.session_state.company.get("email",""))
        if st.form_submit_button("Save Company Settings"):
            st.session_state.company={"name":name,"address":address,"phone":phone,"email":email}; st.success("Company settings saved for this session.")

# ----------------------------- 13 RCC CALCULATOR -----------------------------
elif page=="RCC Calculator":
    section("RCC Calculator","Preliminary RCC quantity and reinforcement-weight tools. Not a structural design or safety certification.")
    tab1,tab2,tab3=st.tabs(["Beam","Column","Slab"])
    with tab1:
        l=st.number_input("Beam length (m)",min_value=0.0,value=4.0,key="rbl"); b=st.number_input("Beam width (m)",min_value=0.0,value=.23,key="rbb"); h=st.number_input("Beam depth (m)",min_value=0.0,value=.45,key="rbh"); st.metric("Concrete volume",f"{l*b*h:.3f} m³")
    with tab2:
        n=st.number_input("Number of columns",min_value=1,value=4); cb=st.number_input("Column width (m)",min_value=0.0,value=.30); cd=st.number_input("Column depth (m)",min_value=0.0,value=.30); ch=st.number_input("Column height (m)",min_value=0.0,value=3.0); st.metric("Total concrete volume",f"{n*cb*cd*ch:.3f} m³")
    with tab3:
        sl=st.number_input("Slab length (m)",min_value=0.0,value=5.0); sw=st.number_input("Slab width (m)",min_value=0.0,value=4.0); stt=st.number_input("Slab thickness (mm)",min_value=0.0,value=125.0); st.metric("Concrete volume",f"{sl*sw*stt/1000:.3f} m³")
    section("Reinforcement weight calculator")
    dia=st.number_input("Bar diameter (mm)",min_value=1.0,value=12.0); length=st.number_input("Total bar length (m)",min_value=0.0,value=100.0); st.metric("Approx. steel weight",f"{dia*dia/162*length:.2f} kg")
    st.warning("Member sizing, reinforcement design, load combinations, detailing and code compliance must be checked by a qualified structural engineer under the applicable Nepal standards.")

# ----------------------------- 14 ROAD & HIGHWAY -----------------------------
elif page=="Road & Highway Estimation":
    section("Road & Highway Estimation","Preliminary geometric quantities for road works.")
    length=st.number_input("Road length (m)",min_value=0.0,value=1000.0); width=st.number_input("Formation width (m)",min_value=0.0,value=6.0); sub=st.number_input("Sub-base thickness (mm)",min_value=0.0,value=150.0); base=st.number_input("Base thickness (mm)",min_value=0.0,value=150.0); surf=st.number_input("Surfacing thickness (mm)",min_value=0.0,value=50.0)
    vals=[("Sub-base",length*width*sub/1000),("Base course",length*width*base/1000),("Surfacing",length*width*surf/1000),("Road surface area",length*width)]
    st.dataframe(pd.DataFrame(vals,columns=["Work item","Quantity (m³ except area m²)"]),use_container_width=True,hide_index=True)
    st.caption("Does not calculate pavement design, drainage design, earthwork cut/fill balance or traffic loading.")
    if st.button("Add road quantities to BOQ"):
        for item,qty in vals[:3]: add_boq(item,"m³",qty,rate_lookup(item),"Roadwork")
        st.success("Road quantities added using available rate-library matches (zero if no matching rate).")

# ----------------------------- 15 BRIDGE ESTIMATION -----------------------------
elif page=="Bridge Estimation":
    section("Bridge Estimation","Preliminary component quantity worksheet. Engineering design and detailed bridge estimates require drawings and specifications.")

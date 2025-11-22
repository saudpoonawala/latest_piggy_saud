# pages/goals.py - Savings goals management

import streamlit as st
from services.goal_service import load_goals, save_goals, piggy_progress
from components.ui import divider


def run():
    """Render the goals management page"""
    st.header("🎯 Savings Goals & Piggy-Bank Progress")
    
    # ------------------------------------
    # 🔒 AUTH CHECK
    # ------------------------------------
    if "logged_in" not in st.session_state or not st.session_state["logged_in"]:
        st.warning("⚠️ Please log in first.")
        return
    
    user_id = st.session_state.get("user_email")
    
    # Load existing goals
    goals = load_goals(user_id)
    
    # ------------------------------------
    # ➕ CREATE NEW GOAL
    # ------------------------------------
    st.subheader("➕ Create a New Goal")
    st.write("Set financial goals to track your savings progress!")
    
    with st.form("goal_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input(
                "Goal Name *",
                placeholder="e.g., Emergency Fund, Vacation, New Car",
                help="Give your goal a descriptive name"
            )
        
        with col2:
            target = st.number_input(
                "Target Amount ($) *",
                min_value=0.0,
                step=100.0,
                format="%.2f",
                help="How much do you want to save?"
            )
        
        description = st.text_area(
            "Description (Optional)",
            placeholder="Add more details about this goal...",
            max_chars=200,
            help="Optional: Add context about why this goal matters"
        )
        
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            submitted = st.form_submit_button(
                "💾 Create Goal",
                use_container_width=True
            )
        
        if submitted:
            # Validation
            if not name.strip():
                st.error("❌ Please provide a goal name.")
            elif target <= 0:
                st.error("❌ Target amount must be greater than $0.")
            elif any(g["name"].lower() == name.lower() for g in goals):
                st.error("❌ A goal with this name already exists.")
            else:
                new_goal = {
                    "name": name.strip(),
                    "target": float(target),
                    "current": 0.0,
                    "description": description.strip() if description else ""
                }
                goals.append(new_goal)
                save_goals(user_id, goals)
                st.success(f"✅ Created goal: **{name}** (${target:,.2f})")
                st.rerun()
    
    divider()
    
    # ------------------------------------
    # 📌 SHOW EXISTING GOALS
    # ------------------------------------
    if not goals:
        st.info("📊 You don't have any goals yet.")
        st.write("👆 Create your first goal above to start tracking your savings!")
        return
    
    st.subheader(f"📌 Your Goals ({len(goals)})")
    
    # Calculate overall progress
    total_target = sum(g.get("target", 0) for g in goals)
    total_current = sum(g.get("current", 0) for g in goals)
    overall_progress = piggy_progress(total_current, total_target)
    
    st.write(f"**Overall Progress**: ${total_current:,.2f} / ${total_target:,.2f}")
    st.progress(overall_progress)
    st.caption(f"{overall_progress * 100:.1f}% complete across all goals")
    
    divider()
    
    # Display each goal
    for idx, g in enumerate(goals):
        with st.container():
            # Goal header
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"### 🎯 {g['name']}")
                if g.get("description"):
                    st.caption(g["description"])
            
            with col2:
                # Delete button
                if st.button(
                    "🗑️ Delete",
                    key=f"delete_btn_{idx}",
                    use_container_width=True,
                    type="secondary"
                ):
                    if f"confirm_delete_{idx}" not in st.session_state:
                        st.session_state[f"confirm_delete_{idx}"] = True
                        st.warning("⚠️ Click again to confirm deletion")
                    else:
                        del goals[idx]
                        save_goals(user_id, goals)
                        del st.session_state[f"confirm_delete_{idx}"]
                        st.success(f"✅ Deleted goal: **{g['name']}**")
                        st.rerun()
            
            # Progress display
            current = g.get("current", 0.0)
            target = g.get("target", 1.0)
            progress = piggy_progress(current, target)
            
            st.write(
                f"**Progress**: ${current:,.2f} / ${target:,.2f} "
                f"({progress * 100:.1f}%)"
            )
            
            # Progress bar with color coding
            if progress >= 1.0:
                st.success("🎉 Goal achieved!")
                st.progress(1.0)
            elif progress >= 0.75:
                st.info("🔥 Almost there!")
                st.progress(progress)
            else:
                st.progress(progress)
            
            # Remaining amount
            remaining = target - current
            if remaining > 0:
                st.caption(f"💰 ${remaining:,.2f} remaining to reach your goal")
            
            # Update progress section
            with st.expander(f"📝 Update Progress for {g['name']}", expanded=False):
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    new_amount = st.number_input(
                        "Current Amount ($)",
                        min_value=0.0,
                        value=float(current),
                        step=10.0,
                        format="%.2f",
                        key=f"goal_amount_{idx}",
                        help="Enter the total amount saved so far"
                    )
                
                with col2:
                    if st.button(
                        "💾 Save",
                        key=f"save_goal_{idx}",
                        use_container_width=True
                    ):
                        goals[idx]["current"] = float(new_amount)
                        save_goals(user_id, goals)
                        st.success(f"✅ Updated **{g['name']}**")
                        st.rerun()
                
                with col3:
                    quick_add = st.number_input(
                        "Quick Add ($)",
                        min_value=0.0,
                        step=10.0,
                        format="%.2f",
                        key=f"quick_add_{idx}",
                        help="Add to current amount"
                    )
                    
                    if st.button(
                        "➕ Add",
                        key=f"add_btn_{idx}",
                        use_container_width=True
                    ):
                        if quick_add > 0:
                            goals[idx]["current"] = float(current + quick_add)
                            save_goals(user_id, goals)
                            st.success(f"✅ Added ${quick_add:,.2f} to **{g['name']}**")
                            st.rerun()
            
            # Divider between goals
            st.markdown("---")
    
    divider()
    
    # ------------------------------------
    # 📊 GOALS SUMMARY
    # ------------------------------------
    st.subheader("📊 Goals Summary")
    
    # Count completed goals
    completed = sum(1 for g in goals if g.get("current", 0) >= g.get("target", 1))
    in_progress = len(goals) - completed
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Goals", len(goals))
    
    with col2:
        st.metric("Completed", completed)
    
    with col3:
        st.metric("In Progress", in_progress)
    
    with col4:
        avg_progress = sum(
            piggy_progress(g.get("current", 0), g.get("target", 1)) 
            for g in goals
        ) / len(goals) if goals else 0
        st.metric("Avg Progress", f"{avg_progress * 100:.0f}%")
    
    divider()
    
    # Tips section
    st.subheader("💡 Tips for Reaching Your Goals")
    
    tips = [
        "🔄 **Automate savings**: Set up automatic transfers to your savings on payday",
        "📊 **Track regularly**: Update your progress weekly to stay motivated",
        "🎯 **Be specific**: Break large goals into smaller, achievable milestones",
        "💰 **Start small**: Even $10/week adds up to $520/year",
        "📉 **Cut expenses**: Review your spending categories to find savings opportunities"
    ]
    
    for tip in tips:
        st.markdown(f"- {tip}")
    
    st.caption(
        "💡 **Pro tip**: Use the Dashboard to get AI-powered recommendations "
        "on how to reach your goals faster!"
    )
# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: muscle_group_controller.py
# Description: Handle muscle group list, search, create, edit, and delete.

from flask import flash, redirect, render_template, request, url_for

from app.muscle_group.forms import MuscleGroupForm
from app.muscle_group.muscle_group_exceptions import MuscleGroupInUseError
from app.muscle_group.muscle_group_manager import MuscleGroupManager


class MuscleGroupController:



    @staticmethod
    def list_muscle_groups():
        search_query = request.args.get("search", "").strip()
        muscle_groups = MuscleGroupManager.search_muscle_groups(search_query)
        return render_template(
            "muscle_group_list.html",
            muscle_groups=muscle_groups,
            search_query=search_query,
        )



    @staticmethod
    def create():
        form = MuscleGroupForm()

        if form.validate_on_submit():
            # Strip WTForms-specific fields before passing to the manager
            data = form.data.copy()
            data.pop("submit", None)
            data.pop("csrf_token", None)

            MuscleGroupManager.create_muscle_group(data)
            flash("Muscle group created successfully!", "success")
            return redirect(url_for("muscle_group.list_muscle_groups"))
        elif request.method == "POST":
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f"{getattr(form, field).label.text}: {error}", "error")

        return render_template(
            "muscle_group_form.html",
            form=form,
            action="create",
        )



    @staticmethod
    def edit(group_id):
        group = MuscleGroupManager.get_muscle_group(group_id)
        form = MuscleGroupForm(obj=group)

        if form.validate_on_submit():
            updated_data = {
                k: v for k, v in form.data.items()
                if k not in ["submit", "csrf_token"]
            }
            MuscleGroupManager.update_muscle_group(group_id, updated_data)
            flash("Muscle group updated successfully!", "info")
            return redirect(url_for("muscle_group.list_muscle_groups"))
        elif request.method == "POST":
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f"{getattr(form, field).label.text}: {error}", "error")

        return render_template(
            "muscle_group_form.html",
            form=form,
            action="edit",
            group=group,
        )



    @staticmethod
    def delete_confirm(group_id):
        # Render the GET-only confirmation page.
        group = MuscleGroupManager.get_muscle_group(group_id)
        return render_template("muscle_group_confirm_delete.html", group=group)

    @staticmethod
    def delete(group_id):
        # The route only accepts POST to perform the deletion.
        try:
            MuscleGroupManager.delete_muscle_group(group_id)
        except MuscleGroupInUseError:
            flash(
                "This muscle group is used by one or more exercises. "
                "Remove or change those exercise references before deleting it.",
                "error",
            )
            return redirect(url_for("muscle_group.list_muscle_groups"))
        flash("Muscle group deleted successfully!", "info")
        return redirect(url_for("muscle_group.list_muscle_groups"))
# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: equipment_controller.py
# Description: Handle equipment list and CRUD requests.

from flask import flash, redirect, render_template, request, url_for

from app.equipment.equipment_exceptions import EquipmentInUseError
from app.equipment.forms import EquipmentForm
from app.equipment.equipment_manager import EquipmentManager


class EquipmentController:
    @staticmethod
    def list_equipment():
        category = request.args.get("category", "").strip()
        sort_by = request.args.get("sort_by", "name").strip()
        sort_order = request.args.get("sort_order", "asc").strip().lower()
        limit_value = request.args.get("limit", "").strip()

        try:
            limit = int(limit_value) if limit_value else None
            if limit is not None and limit <= 0:
                raise ValueError
        except ValueError:
            return render_template(
                "equipment_list.html",
                equipment=[],
                error_message="Result limit must be a positive whole number.",
            )

        equipment = EquipmentManager.get_all_equipment(
            category or None,
            sort_by=sort_by,
            sort_order=sort_order,
            limit=limit,
        )
        return render_template("equipment_list.html", equipment=equipment)

    @staticmethod
    def create():
        form = EquipmentForm()
        if form.validate_on_submit():
            EquipmentManager.create_equipment(EquipmentController._form_data(form))
            flash("Equipment added successfully.", "success")
            return redirect(url_for("equipment.list_equipment"))
        EquipmentController._flash_form_errors(form)
        return render_template("equipment_form.html", form=form, action="create")

    @staticmethod
    def edit(equipment_id):
        equipment = EquipmentManager.get_equipment(equipment_id)
        form = EquipmentForm(obj=equipment)
        if form.validate_on_submit():
            EquipmentManager.update_equipment(
                equipment_id, EquipmentController._form_data(form)
            )
            flash("Equipment updated successfully.", "success")
            return redirect(url_for("equipment.list_equipment"))
        EquipmentController._flash_form_errors(form)
        return render_template(
            "equipment_form.html",
            form=form,
            action="edit",
            equipment=equipment,
        )

    @staticmethod
    def delete_confirm(equipment_id):
        equipment = EquipmentManager.get_equipment(equipment_id)
        return render_template(
            "equipment_confirm_delete.html", equipment=equipment
        )

    @staticmethod
    def delete(equipment_id):
        try:
            EquipmentManager.delete_equipment(equipment_id)
        except EquipmentInUseError:
            flash(
                "This equipment is used by one or more exercises. "
                "Remove or change those exercise references before deleting it.",
                "error",
            )
            return redirect(url_for("equipment.list_equipment"))
        flash("Equipment deleted successfully.", "info")
        return redirect(url_for("equipment.list_equipment"))

    @staticmethod
    def _form_data(form):
        # Pass only model fields to the manager, excluding WTForms metadata.
        return {
            "name": form.name.data.strip(),
            "category": form.category.data.strip(),
            "target_muscle_focus": form.target_muscle_focus.data.strip(),
        }

    @staticmethod
    def _flash_form_errors(form):
        if request.method == "POST":
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f"{getattr(form, field).label.text}: {error}", "error")
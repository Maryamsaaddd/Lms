from secrets import compare_digest, token_urlsafe

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for
)

from database import get_db_connection
from models.eav import (
    EAVModel,
    SUPPORTED_ENTITIES,
    SUPPORTED_DATA_TYPES
)


admin = Blueprint(
    'admin',
    __name__,
    template_folder='../../templates'
)


def require_admin():
    """Require an authenticated administrator."""

    if session.get('user_id') is None:
        return redirect(url_for('authentication.login'))

    if session.get('role') != 'admin':
        abort(403)

    return None


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@admin.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect(url_for('authentication.login'))

    if session.get('role') != 'admin':
        return redirect(url_for('facilities.classrooms'))

    return render_template(
        'dashboard.html',
        total_classrooms=0,
        total_users=0,
        total_bookings=0
    )


# ==========================================
# STAFF DIRECTORY
# ==========================================

@admin.route('/staff')
def staff_directory():

    if 'user_id' not in session:
        return redirect(url_for('authentication.login'))

    if session.get('role') != 'admin':
        return redirect(url_for('facilities.classrooms'))

    return render_template(
        'staff/directory.html',
        staff_members=[]
    )


# ==========================================
# EAV MANAGEMENT
# ==========================================

def _render_eav_page(entity_name, record_id, csrf_token):

    with get_db_connection() as connection:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                a.id,
                a.attribute_name,
                a.data_type,
                a.description
            FROM eav_attributes a
            JOIN eav_entity_types t
                ON a.entity_type_id = t.id
            WHERE t.entity_name = %s
            ORDER BY a.attribute_name
            """,
            (entity_name,)
        )

        attributes = cursor.fetchall()
        cursor.close()

    values = []

    if record_id and record_id.isdigit():
        values = EAVModel.get_attribute_values(
            entity_name,
            int(record_id)
        )

    return render_template(
        'admin/eav.html',
        entity_names=sorted(SUPPORTED_ENTITIES),
        data_types=sorted(SUPPORTED_DATA_TYPES),
        selected_entity=entity_name,
        record_id=record_id or '',
        csrf_token=csrf_token,
        attributes=attributes,
        values=values
    )


@admin.route('/admin/eav', methods=['GET', 'POST'])
def eav_management():

    response = require_admin()

    if response:
        return response

    csrf_token = session.get('eav_csrf_token')

    if csrf_token is None:
        csrf_token = token_urlsafe(32)
        session['eav_csrf_token'] = csrf_token

    if request.method == 'POST':
        entity_name = request.form.get('entity_name', 'users')
        record_id = request.form.get('record_id', '').strip()
    else:
        entity_name = request.args.get('entity_name', 'users')
        record_id = request.args.get('record_id', '').strip()

    try:
        EAVModel.validate_entity_name(entity_name)
    except ValueError:
        abort(400, description="Invalid LMS entity type.")

    if request.method == 'GET':
        return _render_eav_page(
            entity_name,
            record_id,
            csrf_token
        )

    supplied_token = request.form.get('csrf_token', '')

    if not compare_digest(
        csrf_token.encode(),
        supplied_token.encode()
    ):
        abort(
            400,
            description="Reopen the EAV page and submit the form again."
        )

    action = request.form.get('action', '')

    try:

        if action == 'create_attribute':

            attribute_name = request.form.get(
                'attribute_name',
                ''
            ).strip()

            data_type = request.form.get('data_type', '')

            description = request.form.get(
                'description',
                ''
            ).strip() or None

            EAVModel.create_attribute(
                entity_name,
                attribute_name,
                data_type,
                description
            )

            flash(
                "Dynamic attribute created successfully.",
                "success"
            )

        elif action == 'register_entity':

            record_id = request.form.get(
                'record_id',
                ''
            ).strip()

            EAVModel.register_entity(
                entity_name,
                record_id
            )

            flash(
                "LMS record registered successfully.",
                "success"
            )

        elif action == 'set_value':

            record_id = request.form.get(
                'record_id',
                ''
            ).strip()

            attribute_name = request.form.get(
                'attribute_name',
                ''
            ).strip()

            attribute_value = request.form.get(
                'attribute_value',
                ''
            )

            if not attribute_name:
                raise ValueError("Please select an attribute.")

            with get_db_connection() as connection:
                cursor = connection.cursor(dictionary=True)

                cursor.execute(
                    """
                    SELECT id
                    FROM eav_attributes
                    WHERE entity_type_id = (
                        SELECT id
                        FROM eav_entity_types
                        WHERE entity_name = %s
                    )
                    AND attribute_name = %s
                    """,
                    (entity_name, attribute_name)
                )

                attribute = cursor.fetchone()
                cursor.close()

            if not attribute:
                raise ValueError(
                    "The selected attribute does not exist."
                )

            EAVModel.set_attribute_value(
                entity_name,
                record_id,
                attribute_name,
                attribute_value
            )

            flash(
                "Dynamic attribute value saved successfully.",
                "success"
            )

        elif action == 'delete_value':

            record_id = request.form.get(
                'record_id',
                ''
            ).strip()

            attribute_name = request.form.get(
                'attribute_name',
                ''
            ).strip()

            deleted = EAVModel.delete_attribute_value(
                entity_name,
                record_id,
                attribute_name
            )

            if deleted:
                flash(
                    "Dynamic attribute value deleted.",
                    "success"
                )
            else:
                flash(
                    "No matching attribute value was found.",
                    "error"
                )

        else:
            abort(400, description="Invalid EAV operation.")

    except ValueError as exc:
        flash(str(exc), "error")

    except Exception as exc:

        from mysql.connector import IntegrityError

        if isinstance(exc, IntegrityError):
            flash(
                "This attribute may already exist for the selected entity.",
                "error"
            )
        else:
            raise

    return redirect(
        url_for(
            'admin.eav_management',
            entity_name=entity_name,
            record_id=record_id
        ),
        code=303
    )
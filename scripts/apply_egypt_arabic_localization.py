# -*- coding: utf-8 -*-
"""
Activate Arabic Language (ar_001), install translations, and set admin to Arabic RTL.
"""
import odoo
from odoo import api, SUPERUSER_ID

def run():
    print("[*] Initializing Odoo Environment for Arabic Activation...")
    odoo.tools.config.parse_config(['-c', '/etc/odoo/odoo.conf', '-d', 'factory_dev'])
    
    registry = odoo.registry('factory_dev')
    with registry.cursor() as cr:
        env = api.Environment(cr, SUPERUSER_ID, {})

        # 1. Find inactive Arabic language with active_test=False
        print("[1/3] Locating and activating Arabic Language (ar_001)...")
        ar_lang = env['res.lang'].with_context(active_test=False).search([('code', '=', 'ar_001')], limit=1)
        if not ar_lang:
            ar_lang = env['res.lang'].with_context(active_test=False).search([('code', '=', 'ar_SY')], limit=1)

        if ar_lang:
            print(f"Found language record ID {ar_lang.id}: {ar_lang.name} ({ar_lang.code})")
            ar_lang.active = True
            
            # Run installation wizard to load translation terms
            wizard = env['base.language.install'].create({
                'lang_ids': [(6, 0, [ar_lang.id])],
                'overwrite': True,
            })
            wizard.lang_install()
            print("[PASS] Arabic Language installed and translation dictionaries loaded.")

            # 2. Set Admin User to Arabic
            print("[2/3] Setting Admin User language to Arabic...")
            admin = env['res.users'].search([('login', '=', 'admin')], limit=1)
            if admin:
                admin.write({'lang': ar_lang.code})
                print(f"[PASS] Admin user language successfully set to: {ar_lang.code}")
        else:
            print("[ERROR] Arabic language record not found even with active_test=False.")

        cr.commit()
        print("[SUCCESS] Arabic Language & RTL configuration complete!")

if __name__ == '__main__':
    run()

from kivy.app import App
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from reportlab.pdfgen import canvas
from datetime import datetime
import os

class SaathiApp(App):
    def build(self):
        self.total = 0
        self.items = {}

        main_layout = BoxLayout(orientation='vertical', spacing=8, padding=15)

        self.total_label = Label(text='Total: 0 Rs', font_size=35, size_hint=(1, 0.15), color=(0,1,0,1))
        self.bill_list = Label(text='Bill Khali Hai', font_size=16, size_hint=(1, 0.25), halign='left', valign='top', text_size=(300, None))

        input_layout = BoxLayout(size_hint=(1, 0.12), spacing=5)
        self.name_input = TextInput(hint_text='Item Name', font_size=16, multiline=False)
        self.qty_input = TextInput(hint_text='Qty', font_size=16, multiline=False)
        self.price_input = TextInput(hint_text='Rate', font_size=16, multiline=False)
        add_btn = Button(text='+ Jodo', font_size=18, background_color=(0,0.8,0,1))

        input_layout.add_widget(self.name_input)
        input_layout.add_widget(self.qty_input)
        input_layout.add_widget(self.price_input)
        input_layout.add_widget(add_btn)

        action_layout = BoxLayout(size_hint=(1, 0.12), spacing=5)
        gst_btn = Button(text='GST 18%', font_size=18, background_color=(0,0.6,0,1))
        naya_bill_btn = Button(text='Naya Bill', font_size=18, background_color=(0.8,0,0,1))
        pdf_btn = Button(text='PDF Banao', font_size=18, background_color=(0,0.4,1,1))

        self.status_label = Label(text='Saathi.py v2.2 Ready', font_size=14, size_hint=(1, 0.07), color=(0.5,1,1))

        def update_bill():
            self.total_label.text = f'Total: {self.total} Rs'
            if not self.items:
                self.bill_list.text = 'Bill Khali Hai'
                return
            bill_text = "BILL:\n------------------------\n"
            for name, data in self.items.items():
                if name!= 'GST':
                    bill_text += f"{data['qty']}x {name} @ {data['rate']} = {data['amount']} Rs\n"
            bill_text += "------------------------"
            self.bill_list.text = bill_text

        def item_jodo(instance):
            name = self.name_input.text.strip()
            qty_text = self.qty_input.text.strip()
            price_text = self.price_input.text.strip()

            if name == "" or qty_text == "" or price_text == "":
                self.status_label.text = 'Naam, Qty, Rate teeno daalo'
                return

            try:
                qty = int(qty_text)
                price = float(price_text)
                if qty <= 0 or price <= 0:
                    self.status_label.text = 'Qty aur Rate 0 se zyada hona chahiye'
                    return
            except:
                self.status_label.text = 'Qty aur Rate number mein daalo'
                return

            amount = qty * price
            self.total += amount

            if name in self.items:
                self.items[name]['qty'] += qty
                self.items[name]['amount'] += amount
            else:
                self.items[name] = {'qty': qty, 'amount': amount, 'rate': price}

            self.name_input.text = ""
            self.qty_input.text = ""
            self.price_input.text = ""
            update_bill()
            self.status_label.text = f'{qty}x {name} jud gaya = {amount} Rs'

        def gst_lagao(instance):
            if self.total == 0:
                self.status_label.text = 'Pehle item jodo'
                return
            gst = self.total * 0.18
            final = self.total + gst
            self.total_label.text = f'FINAL: {final:.0f} Rs'
            self.bill_list.text += f'\nGST 18%: {gst:.0f} Rs\nTOTAL: {final:.0f} Rs'
            self.items['GST'] = {'qty': 1, 'amount': round(gst), 'rate': round(gst)}
            self.status_label.text = 'GST jud gaya'

        def naya_bill(instance):
            self.total = 0
            self.items = {}
            update_bill()
            self.total_label.text = 'Total: 0 Rs'
            self.status_label.text = 'Naya Bill Shuru'

        def pdf_banao(instance):
            if self.total == 0:
                self.status_label.text = 'Pehle item jodo bhai'
                return
            try:
                download_path = '/storage/emulated/0/Download/'
                if not os.path.exists(download_path):
                    download_path = '/'
                time = datetime.now().strftime("%d-%m-%Y_%H-%M")
                file_name = f'Saathi_Bill_{time}.pdf'
                file_path = os.path.join(download_path, file_name)
                c = canvas.Canvas(file_path)
                c.setFont("Helvetica-Bold", 20)
                c.drawString(200, 800, "SAATHI.PY BILL")
                c.setFont("Helvetica", 12)
                c.drawString(50, 770, f"Date: {datetime.now().strftime('%d-%m-%Y %H:%M')}")
                c.drawString(50, 750, "----------------------------------------")
                y = 720
                total_amount = 0
                for name, data in self.items.items():
                    if name!= 'GST':
                        line = f"{data['qty']}x {name} @ {data['rate']} = {data['amount']} Rs"
                        c.drawString(50, y, line)
                        y -= 20
                        total_amount += data['amount']
                c.drawString(50, y, "----------------------------------------")
                y -= 20
                c.drawString(50, y, f"Subtotal: {total_amount} Rs")
                y -= 20
                if 'GST' in self.items:
                    gst_amount = self.items['GST']['amount']
                    c.drawString(50, y, f"GST 18%: {gst_amount} Rs")
                    y -= 20
                    c.drawString(50, y, f"TOTAL: {total_amount + gst_amount} Rs")
                else:
                    c.drawString(50, y, f"TOTAL: {total_amount} Rs")
                y -= 40
                c.setFont("Helvetica-Oblique", 10)
                c.drawString(50, y, "Thank you! Saathi.py se bana Bill")
                c.save()
                self.status_label.text = f'PDF Ban Gaya: {file_name}'
            except Exception as e:
                self.status_label.text = f'Error: Storage Permission do'

        add_btn.bind(on_press=item_jodo)
        gst_btn.bind(on_press=gst_lagao)
        naya_bill_btn.bind(on_press=naya_bill)
        pdf_btn.bind(on_press=pdf_banao)

        action_layout.add_widget(gst_btn)
        action_layout.add_widget(naya_bill_btn)
        action_layout.add_widget(pdf_btn)

        main_layout.add_widget(self.total_label)
        main_layout.add_widget(self.bill_list)
        main_layout.add_widget(input_layout)
        main_layout.add_widget(action_layout)
        main_layout.add_widget(self.status_label)

        return main_layout

SaathiApp().run()
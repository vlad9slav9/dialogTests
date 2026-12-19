import re

from playwright.sync_api import Page, expect

from pages.components.layout_component import LayoutComponent


class BasePage:
    def __init__(self, page: Page):
        self.page = page
        self.header = LayoutComponent(page)

        self._dropdown_list_without_options = self.page.get_by_text("No options")
        self._loading_indicator = self.page.get_by_text("Загрузка...")
        self._error_snackbar = self.page.locator("#notistack-snackbar")

    def get_field_container(self, field_name: str):
        pattern = re.compile(rf"^{re.escape(field_name)}[\s\*]*$")
        return self.page.locator(
            ".MuiFormControl-root, fieldset, .Document-TextArea, .PropsTextArea, .ViewSwitch"
        ).filter(
            has=self.page.locator(
                "label, legend, .PropsTextArea-Title, .PropsDate-Title, .MuiFormControlLabel-label",
                has_text=pattern,
            )
        )

    def click_checkbox(self, checkbox_id):
        self.page.locator(f'#{checkbox_id} input[type="checkbox"]').click()

    def click_classifier(self, classifier_name):
        self.page.get_by_role("textbox", name=classifier_name, exact=True).click()

    def assert_dropdown_list_contain_text(self, search_text):
        options_locator = self.page.locator("role=option")
        expect(options_locator).not_to_have_count(0)
        all_options = options_locator.all()
        for option in all_options:
            expect(option).to_contain_text(search_text, ignore_case=True)

    def assert_dropdown_list_not_contain_text(self, search_text):
        options_locator = self.page.locator("role=option")
        expect(options_locator).not_to_have_count(0)
        all_options = options_locator.all()
        for option in all_options:
            expect(option).not_to_contain_text(search_text, ignore_case=True)

    def assert_dropdown_list_contain_options(
        self, classifier_name, users_values, fill_field=False
    ):
        if isinstance(users_values, str):
            users_values = [users_values]
        self.click_classifier(classifier_name)
        for user_value in users_values:
            if fill_field:
                search_prefix = user_value[:3]
                self.enter_text_in_the_classifier(classifier_name, search_prefix)
                expect(
                    self.page.get_by_role("option", name=user_value, exact=True)
                ).to_be_visible()
                self.clear_classifier_by_name(classifier_name)
            else:
                expect(
                    self.page.get_by_role("option", name=user_value, exact=True)
                ).to_be_visible()

    def assert_dropdown_list_not_contain_options(
        self, classifier_name, users_values, fill_field=True
    ):
        if isinstance(users_values, str):
            users_values = [users_values]
        self.click_classifier(classifier_name)
        for user_value in users_values:
            if fill_field:
                search_prefix = user_value[:3]
                self.enter_text_in_the_classifier(classifier_name, search_prefix)
                expect(
                    self.page.get_by_role("option", name=user_value, exact=True)
                ).to_be_hidden()
                self.clear_classifier_by_name(classifier_name)
            else:
                expect(
                    self.page.get_by_role("option", name=user_value, exact=True)
                ).to_be_hidden()

    def assert_dropdown_list_without_options(self):
        expect(self._loading_indicator).to_be_hidden()
        options_locator = self.page.locator("role=option")
        expect(options_locator).to_have_count(0)
        expect(self._dropdown_list_without_options).to_be_visible()

    def assert_snackbar_displayed(self, notification_text):
        expect(self._error_snackbar).to_have_text(notification_text)

    def is_field_empty(self, field_id: str, field_type: str) -> bool:
        container = self.page.locator(f"#{field_id}")
        if field_type == "classifier":
            if container.locator(".MuiChip-root, .MuiAutocomplete-tag").count() > 0:
                return False
            input_elem = container.locator(
                ' .MuiAutocomplete-root:not([class*="GroupsPicker"]) input, textarea'
            )
            if input_elem.input_value():
                return False
        elif field_type == "property":
            prop_elem = container.locator("input, textarea:visible")
            if prop_elem.input_value():
                return False
        elif field_type == "checkbox":
            checkbox_elem = container.locator('input[type="checkbox"]')
            if checkbox_elem.is_checked():
                return False
        else:
            raise ValueError(f"Неподдерживаемый тип поля: {field_type}")
        return True

    def enter_text_in_the_classifier(self, classifier_name, text):
        classifier = self.page.get_by_role("textbox", name=classifier_name)
        classifier.press_sequentially(text)

    def clear_classifier_by_name(self, classifier_name):
        classifier_locator = self.page.get_by_role(
            "textbox", name=classifier_name, exact=True
        )
        classifier_locator.clear()

    def clear_classifier_by_id(self, classifier_id):
        classifier_locator = self.page.locator(f"#{classifier_id}")
        classifier_locator.press("Control+A")
        classifier_locator.press("Backspace")

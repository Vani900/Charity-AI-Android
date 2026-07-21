describe('Validation Appium Test Suite', () => {
    it('TC-VAL-001: Should show error for invalid email format', async () => {
        const emailInput = await $('~emailInput');
        const loginBtn = await $('~loginButton');

        await emailInput.setValue('invalid-email');
        await loginBtn.click();

        const errorMsg = await $('~emailErrorText');
        await expect(errorMsg).toBeDisplayed();
        await expect(errorMsg).toHaveText('Please enter a valid email address');
    });

    it('TC-VAL-002: Should show error for short password', async () => {
        const passInput = await $('~passwordInput');
        const loginBtn = await $('~loginButton');

        await passInput.setValue('123');
        await loginBtn.click();

        const errorMsg = await $('~passwordErrorText');
        await expect(errorMsg).toBeDisplayed();
    });
});

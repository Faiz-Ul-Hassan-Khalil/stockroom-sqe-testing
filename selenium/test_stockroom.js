
const { Builder, By, until, Select } = require("selenium-webdriver");
const chrome = require("selenium-webdriver/chrome");
const fs = require("fs");
const path = require("path");

const BASE_URL = "http://127.0.0.1:5000";
const SCREENSHOT_DIR = path.join(__dirname, "screenshots");
const LOG_FILE = path.join(__dirname, "results.log");

let passedTests = 0;
let failedTests = 0;

async function createDriver() {
    const options = new chrome.Options();

    options.addArguments("--headless=new");
    options.addArguments("--no-sandbox");
    options.addArguments("--disable-dev-shm-usage");
    options.addArguments("--window-size=1366,900");

    return await new Builder()
        .forBrowser("chrome")
        .setChromeOptions(options)
        .build();
}

async function saveScreenshot(driver, filename) {
    const image = await driver.takeScreenshot();

    fs.writeFileSync(
        path.join(SCREENSHOT_DIR, filename),
        image,
        "base64"
    );
}

async function logResult(testId, description, status, details) {
    const entry =
        `${new Date().toISOString()} | ${testId} | ${description} | ${status} | ${details}\n`;

    fs.appendFileSync(LOG_FILE, entry);
    console.log(entry.trim());
}

async function runTest(testId, description, testFunction) {
    let driver;

    try {
        driver = await createDriver();
        await testFunction(driver);

        passedTests++;

        await logResult(
            testId,
            description,
            "PASS",
            "Expected result achieved"
        );
    } catch (error) {
        failedTests++;

        console.error(error.stack);

        await logResult(
            testId,
            description,
            "FAIL",
            error.message
        );

        if (driver) {
            try {
                await saveScreenshot(
                    driver,
                    `${testId}_failure.png`
                );
            } catch (_) {
                // Preserve the original test failure.
            }
        }
    } finally {
        if (driver) {
            await driver.quit();
        }
    }
}

// Helper: wait for a field and enter text.
async function fillField(driver, fieldId, value) {
    const locator = By.id(fieldId);

    const field = await driver.wait(
        until.elementLocated(locator),
        10000
    );

    await driver.wait(
        until.elementIsVisible(field),
        10000
    );

    await driver.executeScript(
        "arguments[0].scrollIntoView({block: 'center'});",
        field
    );

    await driver.wait(
        until.elementIsEnabled(field),
        10000
    );

    await field.clear();
    await field.sendKeys(value);
}

// Helper: select an option from a native dropdown.
async function selectOption(driver, fieldId, optionText) {
    const locator = By.id(fieldId);

    const field = await driver.wait(
        until.elementLocated(locator),
        10000
    );

    await driver.wait(
        until.elementIsVisible(field),
        10000
    );

    await driver.executeScript(
        "arguments[0].scrollIntoView({block: 'center'});",
        field
    );

    const dropdown = new Select(field);
    await dropdown.selectByVisibleText(optionText);
}

// TC-01: Valid login
async function testValidLogin(driver) {
    await driver.get(`${BASE_URL}/login`);

    await fillField(driver, "username", "rahul");
    await fillField(driver, "password", "Demo@2026");

    await driver.findElement(
        By.css('button[type="submit"]')
    ).click();

    await driver.wait(
        async () => !(await driver.getCurrentUrl()).includes("/login"),
        10000
    );

    await saveScreenshot(
        driver,
        "TC-01_valid_login.png"
    );
}

// TC-02: Invalid login
async function testInvalidLogin(driver) {
    await driver.get(`${BASE_URL}/login`);

    await fillField(driver, "username", "rahul");
    await fillField(driver, "password", "WrongPassword123");

    await driver.findElement(
        By.css('button[type="submit"]')
    ).click();

    const alertLocator = By.css('[role="alert"]');

    await driver.wait(
        async () => {
            const alert = await driver.findElement(alertLocator);
            const message = await alert.getText();

            return message.includes(
                "Invalid username or password."
            );
        },
        10000
    );

    const alert = await driver.findElement(alertLocator);
    const message = await alert.getText();

    if (!message.includes("Invalid username or password.")) {
        throw new Error(
            `Unexpected login error message: ${message}`
        );
    }

    await saveScreenshot(
        driver,
        "TC-02_invalid_login.png"
    );
}

// TC-08: Invalid SKU
async function testInvalidSKU(driver) {
    // Login as manager first.
    await driver.get(`${BASE_URL}/login`);

    await fillField(driver, "username", "rahul");
    await fillField(driver, "password", "Demo@2026");

    await driver.findElement(
        By.css('button[type="submit"]')
    ).click();

    await driver.wait(
        async () => !(await driver.getCurrentUrl()).includes("/login"),
        10000
    );

    // Open product creation page.
    await driver.get(`${BASE_URL}/products/new`);

    await driver.wait(
        until.elementLocated(By.id("sku")),
        10000
    );

    // Enter an invalid SKU.
    await fillField(driver, "sku", "invalid-sku");

    // Submit the form.
    const skuField = await driver.findElement(By.id("sku"));

    const productForm = await skuField.findElement(
        By.xpath("./ancestor::form")
    );

    await productForm.submit();

    // Verify the expected validation message.
    const expectedMessage =
        "Use the format ABC-DE-1234, e.g. ACC-KB-0012.";

    await driver.wait(
        async () => {
            const pageText = await driver.findElement(
                By.tagName("body")
            ).getText();

            return pageText.includes(expectedMessage);
        },
        10000
    );

    await saveScreenshot(
        driver,
        "TC-08_invalid_sku.png"
    );
}

// Run all three tests sequentially.
async function main() {
    fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });
    fs.writeFileSync(LOG_FILE, "");

    await runTest(
        "TC-01",
        "Valid login",
        testValidLogin
    );

    await runTest(
        "TC-02",
        "Invalid login",
        testInvalidLogin
    );

    await runTest(
        "TC-08",
        "Invalid SKU",
        testInvalidSKU
    );

    console.log("\nSelenium test execution completed.");
    console.log(`Passed: ${passedTests}`);
    console.log(`Failed: ${failedTests}`);
    console.log(`Screenshots: ${SCREENSHOT_DIR}`);
    console.log(`Execution log: ${LOG_FILE}`);
}

main().catch(error => {
    console.error("Test runner error:", error);
    process.exitCode = 1;
});

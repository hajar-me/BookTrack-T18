/* Run only with disposable seed data on localhost. Requires Playwright and Chromium. */
const {chromium}=require("playwright"),fs=require("fs"),assert=require("node:assert/strict");
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true});
 try {
 const p=await browser.newPage({viewport:{width:1280,height:850}});
 p.setDefaultTimeout(10000);
 const base="http://127.0.0.1:5500/", go=async name=>{await p.goto(base+name+".html",{waitUntil:"domcontentloaded"})};
 const fill=(n,v)=>p.locator('[name="'+n+'"]').first().fill(v);
 const click=t=>p.getByRole("button",{name:t,exact:true}).first().click();
 const see=t=>p.getByText(t,{exact:false}).filter({visible:true}).first().waitFor({state:"visible"});
 const snap=async n=>{assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await p.screenshot({path:"docs/evidence/"+n+".png"})};
 const pass=t=>console.log("PASS | "+t);
 const login=async(email,password)=>{await go("login");await fill("email",email);await fill("password",password);await click("Sign in")};
 const uid=Date.now(),email="qa"+uid+"@example.test",pwd="TestDemo42!";
 p.on("dialog",d=>d.accept());p.on("pageerror",e=>console.error(e.message));
 await go("register");await fill("name","Test Reader");await fill("email",email);await fill("password",pwd);await fill("confirm",pwd);await click("Create account");await see("Account created");pass("Account created");
 await login(email,"WrongDemo");await see("Incorrect email or password");pass("Invalid password rejected");
 await login(email,pwd);await see("Welcome, Test Reader");pass("Reader dashboard opened");
 await go("admin");await p.waitForURL("**/dashboard.html");pass("Reader redirected from admin");
 await go("books");await see("Page 1 of 2");await snap("catalogue");await click("Next");await see("Page 2 of 2");pass("Second catalogue page shown");
 await p.fill("#bookSearch","Atomic Habits");await p.waitForFunction(()=>document.querySelectorAll(".book-card").length===1);await see("James Clear");pass("Search returned Atomic Habits alone");
 await p.getByText("Details",{exact:true}).first().click();await see("320 pages");await snap("detail");pass("Book detail showed 320 pages");
 await click("Add to tracker");await see("Not started");pass("Record created at zero");
 await click("Update progress");await see("Update reading progress");await fill("pages_read","80");await click("Save progress");await see("25%");await snap("tracker");pass("80 of 320 displayed as 25%");
 await p.reload();await see("25%");pass("Progress survived reload");
 await click("Delete");await see("No reading records");pass("Record removed");
 await go("clubs");await see("Beyond Earth");await snap("clubs");await click("Join club");await see("Joined book club");await click("Leave club");await see("Left book club");pass("Joined and left club");
 await fill("name","Test club");await p.locator("#clubForm button[type=submit]").click();await see("Club created");pass("Club created with membership");
 await click("Edit");await p.waitForFunction(()=>document.querySelector("#clubForm [name=name]").value==="Test club");await fill("name","Revised club");await p.locator("#clubForm button[type=submit]").click();await see("Club updated");await see("Revised club");pass("Club renamed");
 await click("Delete");await see("Club deleted");pass("Club removed");
 await click("Log out");await p.waitForURL("**/login.html");pass("Logout returned to login");
 await login("admin@example.test","AdminDemo42!");await see(email);pass("Admin listed new account");
 const row=p.locator(".user-line").filter({hasText:email});
 await row.getByText("Edit user").click();await p.fill("#userEditor [name=name]","Updated Reader");await click("Save user");await see("Updated Reader");pass("Admin updated reader name");
 await row.getByText("Delete user").click();await see("User deleted");await snap("admin");pass("Admin deleted disposable user");
 await go("books");await see("Page 1 of 2");await fill("title","AAA QA Book");await fill("author","Demo");await fill("genre","Fiction");await fill("total_pages","99");await click("Save book");await see("Book added.");pass("Admin added title");
 const book=p.locator(".book-card").filter({hasText:"AAA QA Book"});
 await book.getByText("Edit",{exact:true}).click();await p.waitForFunction(()=>document.querySelector("[name=title]").value==="AAA QA Book");await fill("total_pages","100");await click("Save book");await book.getByText("100 pages").waitFor();pass("Admin edited page count");
 await book.getByText("Delete",{exact:true}).click();await see("Book deleted");pass("Admin removed title");
 await click("Log out");await p.waitForURL("**/login.html");await login("reader@example.test","ReaderDemo42!");await see("The Hobbit");await snap("dashboard");pass("Seeded reader dashboard showed The Hobbit");
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

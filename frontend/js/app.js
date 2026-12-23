/* BookTrack frontend — original Chapter & Co. design, connected to Flask REST API. */
const API_BASE = "http://127.0.0.1:5000/api";
const $ = selector => document.querySelector(selector);
const session = () => {
    try { return JSON.parse(sessionStorage.getItem("user")) || null; }
    catch { return null; }
};
const isAdmin = () => session()?.role === "admin";
const escapeHtml = value => String(value ?? "").replace(/[&<>"']/g, ch =>
    ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
const statusText = status => ({not_started:"Not started",reading:"Reading",completed:"Completed"}[status] || status);
const empty = text => '<p class="muted">' + escapeHtml(text) + '</p>';
const numberId = value => Number(value);

function alertMsg(message, type = "success") {
    const area = $("#alertArea");
    if (area) {
        area.innerHTML = '<div class="alert alert-' + type + '" role="alert">' + escapeHtml(message) + '</div>';
        area.scrollIntoView({block:"nearest",behavior:"smooth"});
    }
}
function clearSession() {
    sessionStorage.removeItem("token");
    sessionStorage.removeItem("user");
}
async function api(path, method = "GET", data = undefined) {
    const headers = {Accept:"application/json"};
    const token = sessionStorage.getItem("token");
    if (token) headers.Authorization = "Bearer " + token;
    if (data !== undefined) headers["Content-Type"] = "application/json";
    let response;
    try {
        response = await fetch(API_BASE + path, {
            method,headers,
            ...(data === undefined ? {} : {body:JSON.stringify(data)})
        });
    } catch {
        throw new Error("Cannot connect to BookTrack. Check that Flask is running on port 5000.");
    }
    let result;
    try { result = await response.json(); }
    catch { throw new Error("The server did not return valid JSON."); }
    if (response.status === 401 && path !== "/auth/login") {
        clearSession();
        location.href = "login.html?expired=1";
        throw new Error("Please sign in again.");
    }
    if (!response.ok || !result.success) throw new Error(result.message || "Request failed.");
    return result.data;
}
function reportError(error) { alertMsg(error.message || "Something went wrong.","danger"); }
async function withBusy(button, action) {
    if (button?.disabled) return;
    if (button) {
        button.disabled = true;
        button.setAttribute("aria-busy","true");
        const spinner=document.createElement("span");
        spinner.className="spinner-border spinner-border-sm me-2";
        spinner.setAttribute("aria-hidden","true");
        button.prepend(spinner);
    }
    try { await action(); }
    catch (error) { reportError(error); }
    finally { if (button) {
        button.querySelector(".spinner-border")?.remove();
        button.removeAttribute("aria-busy");
        button.disabled = false;
    } }
}
function handleForm(form, fn) {
    form.addEventListener("submit", event => {
        event.preventDefault();
        withBusy(event.submitter || form.querySelector('button[type="submit"]'), () => fn(form));
    });
}
function handleActions(container, handler) {
    container.addEventListener("click", event => {
        const button = event.target.closest("button[data-action]");
        if (!button || !container.contains(button)) return;
        withBusy(button, () => handler(button.dataset.action, numberId(button.dataset.id)));
    });
}
function action(label, name, id, style = "outline-secondary") {
    return '<button type="button" class="btn btn-' + style + ' btn-sm" data-action="' +
        name + '" data-id="' + numberId(id) + '">' + escapeHtml(label) + '</button>';
}
function setNav() {
    const loggedIn = Boolean(sessionStorage.getItem("token") && session());
    document.querySelectorAll(".requires-user").forEach(el => el.hidden = !loggedIn);
    document.querySelectorAll(".guest-only").forEach(el => el.hidden = loggedIn);
    document.querySelectorAll(".requires-admin").forEach(el => el.hidden = !loggedIn || !isAdmin());
    if (loggedIn) $("#navUser").textContent = session().name;
    if ($("#exploreLink")) $("#exploreLink").href = loggedIn ? "books.html" : "login.html";
    $("#logoutBtn").addEventListener("click", event => withBusy(event.currentTarget, async () => {
        await api("/auth/logout","POST");
        clearSession();
        location.href = "login.html";
    }));
}
function formData(form) { return Object.fromEntries(new FormData(form)); }
function scrollToForm(el) { el.scrollIntoView({behavior:"smooth",block:"start"}); }

function initAuth(page) {
    if (page === "login") {
        if (new URLSearchParams(location.search).has("registered")) alertMsg("Account created. Sign in with your new credentials.");
        if (new URLSearchParams(location.search).has("expired")) alertMsg("Please sign in again.","warning");
        handleForm($("#loginForm"), async form => {
            const {email,password} = formData(form);
            const result = await api("/auth/login","POST",{email,password});
            sessionStorage.setItem("token",result.token);
            sessionStorage.setItem("user",JSON.stringify(result.user));
            location.href = result.user.role === "admin" ? "admin.html" : "dashboard.html";
        });
    } else {
        handleForm($("#registerForm"),async form => {
            const {name,email,password,confirm} = formData(form);
            if (password !== confirm) throw new Error("Passwords do not match.");
            if (new TextEncoder().encode(password).length > 72) throw new Error("Password must not exceed 72 UTF-8 bytes.");
            await api("/auth/register","POST",{name,email,password});
            location.href = "login.html?registered=1";
        });
    }
}
function stats(items) {
    return items.map(([name,value]) => '<article class="stat"><b>' + escapeHtml(value) +
        '</b><span>' + escapeHtml(name) + '</span></article>').join("");
}
function progressBar(record) {
    const percentage = Math.min(100,Math.max(0,Number(record.progress_percentage)||0));
    return '<div class="record-meta"><span>' + Number(record.pages_read) + ' / ' +
        Number(record.total_pages) + ' pages</span><strong>' + percentage + '%</strong></div>' +
        '<div class="progress" role="progressbar" aria-label="Reading progress" aria-valuenow="' +
        percentage + '" aria-valuemin="0" aria-valuemax="100"><div class="progress-bar" style="width:' +
        percentage + '%"></div></div><span class="status-label">' + escapeHtml(statusText(record.status)) + '</span>';
}
async function initDashboard() {
    $("#welcome").textContent = "Welcome, " + session().name + "!";
    const [records,clubs] = await Promise.all([api("/reading-records?scope=mine"),api("/clubs")]);
    const reading = records.filter(record => record.status === "reading");
    const joined = clubs.filter(club => club.is_member);
    $("#dashboardStats").innerHTML = stats([
        ["Books tracked",records.length],["Currently reading",reading.length],
        ["Completed",records.filter(record=>record.status==="completed").length],["Joined clubs",joined.length]
    ]);
    $("#dashboardBooks").innerHTML = reading.map(record => '<article class="book-card"><div class="cover">' +
        escapeHtml(record.title) + '</div><h3>' + escapeHtml(record.title) + '</h3><p>' + escapeHtml(record.author) +
        '</p>' + progressBar(record) + '<div class="action-row"><a class="btn btn-outline-success btn-sm" href="progress.html">Update progress</a></div></article>').join("") ||
        empty("No books currently in progress. Explore the book catalogue to get started.");
    $("#dashboardClubs").innerHTML = joined.map(club => '<article class="club-card"><h3>' +
        escapeHtml(club.name) + '</h3><p>' + escapeHtml(club.description) + '</p><small>' +
        Number(club.member_count) + ' members</small></article>').join("") || empty("You have not joined any clubs yet.");
}
async function initBooks() {
    const form = $("#bookForm"), grid = $("#bookGrid"), filter = $("#genreFilter"), search = $("#bookSearch");
    let editId = null, requestNumber = 0, timer;
    function resetEditor() {
        editId = null; form.reset(); $("#bookFormHeading").textContent = "Add a book";
        $("#cancelBookEdit").hidden = true;
    }
    async function genres() {
        const all = await api("/books");
        const selected = filter.value;
        filter.replaceChildren(new Option("All genres",""));
        [...new Set(all.map(book=>book.genre))].sort().forEach(genre=>filter.add(new Option(genre,genre)));
        if ([...filter.options].some(option=>option.value===selected)) filter.value=selected;
    }
    let page=1;
    async function render(target=1) {
        const sequence = ++requestNumber;
        const params = new URLSearchParams();
        if (search.value.trim()) params.set("search",search.value.trim());
        if (filter.value) params.set("genre",filter.value);
        params.set("page",target);
        params.set("size",10);
        const result = await api("/books?"+params);
        if (sequence !== requestNumber) return;
        const pages=Math.max(1,Math.ceil(result.total/result.size));
        if(target>pages)return render(pages);
        page=target;
        const books=result.items;
        $("#pager").hidden=pages===1;
        $("#previousPage").disabled=page===1;
        $("#nextPage").disabled=page===pages;
        $("#pageInfo").textContent="Page "+page+" of "+pages+" · "+result.total+" books";
        grid.innerHTML = books.map(book => '<article class="book-card"><div class="cover">' + escapeHtml(book.title) +
            '</div><h3>' + escapeHtml(book.title) + '</h3><p>' + escapeHtml(book.author) + ' · ' + escapeHtml(book.genre) +
            '</p><small>' + Number(book.total_pages) + ' pages</small><div class="action-row">' +
            '<a class="btn btn-outline-secondary" href="book.html?id='+Number(book.id)+'">Details</a>' +
            action("Add to tracker","track",book.id,"primary") +
            (isAdmin() ? action("Edit","edit",book.id) + action("Delete","delete",book.id,"outline-danger") : "") +
            '</div></article>').join("") || empty("No books match your search.");
    }
    $("#previousPage").onclick=()=>render(page-1).catch(reportError);
    $("#nextPage").onclick=()=>render(page+1).catch(reportError);
    search.addEventListener("input",()=>{clearTimeout(timer); timer=setTimeout(()=>render().catch(reportError),250);});
    filter.addEventListener("change",()=>render().catch(reportError));
    $("#cancelBookEdit").addEventListener("click",resetEditor);
    if (isAdmin()) handleForm(form,async f=>{
        const values = formData(f);
        const payload = {title:values.title,author:values.author,genre:values.genre,total_pages:Number(values.total_pages)};
        const editing = editId !== null;
        await api(editing ? "/books/" + editId : "/books",editing ? "PUT" : "POST",payload);
        resetEditor(); await genres(); await render();
        alertMsg(editing ? "Book updated." : "Book added.");
    });
    handleActions(grid, async (kind,id)=>{
        if (kind==="track") {
            await api("/reading-records","POST",{book_id:id,pages_read:0});
            alertMsg("Book added to your reading tracker.");
        } else if (kind==="edit" && isAdmin()) {
            const book=await api("/books/"+id);
            editId=id;
            ["title","author","genre","total_pages"].forEach(key=>form.elements[key].value=book[key]);
            $("#bookFormHeading").textContent="Edit book";$("#cancelBookEdit").hidden=false;
            scrollToForm($("#bookEditor"));
        } else if (kind==="delete" && isAdmin()) {
            if (!confirm("Delete this book and all its reading records?")) return;
            await api("/books/"+id,"DELETE"); if(editId===id)resetEditor();
            await genres(); await render(); alertMsg("Book deleted.");
        }
    });
    await genres(); await render();
}
async function initClubs() {
    const form=$("#clubForm"), list=$("#clubList"), members=$("#memberPanel");
    let editId=null, memberClub=null;
    function resetEditor() {
        editId=null;form.reset();$("#clubFormHeading").textContent="Create a book club";
        $("#cancelClubEdit").hidden=true;
    }
    async function render() {
        const clubs=await api("/clubs");
        list.innerHTML=clubs.map(club=>{
            const canEdit=isAdmin() || Number(club.created_by)===Number(session().id);
            return '<article class="club-card"><h3>'+escapeHtml(club.name)+'</h3><p>'+escapeHtml(club.description || "No description")+
                '</p><small>By '+escapeHtml(club.creator_name)+' · '+Number(club.member_count)+' members</small><div class="action-row">'+
                action(club.is_member?"Leave club":"Join club",club.is_member?"leave":"join",club.id,club.is_member?"outline-secondary":"primary")+
                action("View members","members",club.id)+(canEdit?action("Edit","edit",club.id)+action("Delete","delete",club.id,"outline-danger"):"")+
                '</div></article>';
        }).join("")||empty("No book clubs yet. Create the first one!");
    }
    async function showMembers(id,scroll=true) {
        const [club,users]=await Promise.all([api("/clubs/"+id),api("/clubs/"+id+"/members")]);
        memberClub=id;members.hidden=false;$("#memberTitle").textContent=club.name+" · Members";
        $("#memberList").innerHTML=users.map(user=>'<div class="member-row">'+escapeHtml(user.name)+'</div>').join("")||empty("No members.");
        if(scroll) scrollToForm(members);
    }
    $("#closeMembers").addEventListener("click",()=>{members.hidden=true;memberClub=null;});
    $("#cancelClubEdit").addEventListener("click",resetEditor);
    handleForm(form,async f=>{
        const {name,description}=formData(f), editing=editId!==null;
        const club=await api(editing?"/clubs/"+editId:"/clubs",editing?"PUT":"POST",{name,description});
        resetEditor();await render();if(memberClub===club.id)await showMembers(club.id,false);
        alertMsg(editing?"Club updated.":"Club created. You are now a member.");
    });
    handleActions(list,async(kind,id)=>{
        if(kind==="members"){await showMembers(id);return;}
        if(kind==="edit"){
            const club=await api("/clubs/"+id);editId=id;
            form.elements.name.value=club.name;form.elements.description.value=club.description||"";
            $("#clubFormHeading").textContent="Edit book club";$("#cancelClubEdit").hidden=false;
            scrollToForm(form);return;
        }
        if(kind==="delete"){
            if(!confirm("Delete this book club and its memberships?"))return;
            await api("/clubs/"+id,"DELETE");if(editId===id)resetEditor();
            if(memberClub===id){memberClub=null;members.hidden=true;}
        } else {
            await api("/clubs/"+id+"/"+kind,kind==="join"?"POST":"DELETE");
            if(memberClub===id)await showMembers(id,false);
        }
        await render();alertMsg(kind==="delete"?"Club deleted.":kind==="join"?"Joined book club.":"Left book club.");
    });
    await render();
}
function renderReadingRows(records,admin=false){
    return records.map(record=>'<article class="record-row"><h3>'+escapeHtml(record.title)+'</h3><p class="muted small">'+
        escapeHtml(record.author)+(admin?" · Reader: "+escapeHtml(record.user_name):"")+'</p>'+progressBar(record)+
        '<div class="action-row">'+action("Update progress","edit",record.id)+action("Delete","delete",record.id,"outline-danger")+
        '</div></article>').join("")||empty("No reading records found.");
}
async function initReading(){
    const form=$("#progressForm"),list=$("#progressList"),select=$("#progressBook"),status=$("#statusFilter");
    let editId=null,books=[];
    function resetEditor(){
        editId=null;form.reset();select.disabled=false;form.elements.pages_read.max=2147483647;
        $("#readingFormHeading").textContent="Add a reading record";$("#cancelProgressEdit").hidden=true;
    }
    async function loadBooks(){
        books=await api("/books");select.replaceChildren(new Option("Select a book",""));
        books.forEach(book=>select.add(new Option(book.title+" ("+book.total_pages+" pages)",book.id)));
    }
    select.addEventListener("change",()=>{
        const book=books.find(book=>Number(book.id)===Number(select.value));
        form.elements.pages_read.max=book?book.total_pages:2147483647;
    });
    async function render(){
        const suffix=status.value?"&status="+encodeURIComponent(status.value):"";
        const records=await api("/reading-records?scope=mine"+suffix);
        list.innerHTML=renderReadingRows(records);
    }
    status.addEventListener("change",()=>render().catch(reportError));
    $("#cancelProgressEdit").addEventListener("click",resetEditor);
    handleForm(form,async f=>{
        const editing=editId!==null, pages_read=Number(f.elements.pages_read.value);
        await api(editing?"/reading-records/"+editId:"/reading-records",editing?"PUT":"POST",
            editing?{pages_read}:{book_id:Number(select.value),pages_read});
        resetEditor();await render();alertMsg(editing?"Reading progress updated.":"Reading record created.");
    });
    handleActions(list,async(kind,id)=>{
        if(kind==="edit"){
            const record=await api("/reading-records/"+id);editId=id;
            select.value=String(record.book_id);select.disabled=true;
            form.elements.pages_read.value=record.pages_read;form.elements.pages_read.max=record.total_pages;
            $("#readingFormHeading").textContent="Update reading progress";$("#cancelProgressEdit").hidden=false;
            scrollToForm($("#readingEditor"));
        }else{
            if(!confirm("Remove this book from your reading tracker?"))return;
            await api("/reading-records/"+id,"DELETE");if(editId===id)resetEditor();
            await render();alertMsg("Reading record deleted.");
        }
    });
    await loadBooks();await render();
}
async function initAdmin(){
    let directory=[],userId=null;
    const editor=$("#userEditor");
    $("#cancelUser").onclick=()=>{editor.hidden=true;userId=null;};
    handleForm(editor,async f=>{
        const user=await api("/admin/users/"+userId,"PUT",formData(f));
        if(user.id===session().id){sessionStorage.setItem("user",JSON.stringify(user));$("#navUser").textContent=user.name;}
        editor.hidden=true; userId=null; await render(); alertMsg("Account updated.");
    });
    const userList=$("#adminUsers"),recordList=$("#adminRecords"),form=$("#adminProgressForm");
    let editId=null;
    function resetEditor(){editId=null;form.reset();form.hidden=true;}
    async function render(){
        const [users,books,clubs,records]=await Promise.all([api("/admin/users"),api("/books"),api("/clubs"),api("/reading-records")]);
        $("#adminStats").innerHTML=stats([["Books",books.length],["Users",users.length],["Clubs",clubs.length],["Reading records",records.length]]);
        directory=users;
        userList.innerHTML=users.map(user=>'<div class="record-row user-line"><div><strong>'+escapeHtml(user.name)+
            '</strong><div class="muted small">'+escapeHtml(user.email)+' · '+escapeHtml(user.role)+'</div></div>'+
            action("Edit user","edit",user.id)+(Number(user.id)!==Number(session().id)?action("Delete user","delete",user.id,"outline-danger"):'<span class="status-label">Your account</span>')+'</div>').join("")||empty("No users.");
        recordList.innerHTML=renderReadingRows(records,true);
    }
    handleActions(userList,async(kind,id)=>{
        if(kind==="edit"){
            const user=directory.find(u=>u.id===id);
            editor.elements.name.value=user.name;
            editor.elements.email.value=user.email;
            userId=id;editor.hidden=false;scrollToForm(editor);return;
        }
        if(!confirm("Delete this user and their related records and clubs?"))return;
        await api("/admin/users/"+id,"DELETE");if(id===userId)editor.hidden=true;resetEditor();await render();alertMsg("User deleted.");
    });
    $("#cancelAdminProgressEdit").addEventListener("click",resetEditor);
    handleForm(form,async f=>{
        await api("/reading-records/"+editId,"PUT",{pages_read:Number(f.elements.pages_read.value)});
        resetEditor();await render();alertMsg("Reading record updated.");
    });
    handleActions(recordList,async(kind,id)=>{
        if(kind==="edit"){
            const record=await api("/reading-records/"+id);editId=id;form.hidden=false;
            $("#adminRecordLabel").textContent=record.user_name+" · "+record.title;
            form.elements.pages_read.value=record.pages_read;form.elements.pages_read.max=record.total_pages;
            scrollToForm(form);
        }else{
            if(!confirm("Delete this reading record?"))return;
            await api("/reading-records/"+id,"DELETE");if(editId===id)resetEditor();
            await render();alertMsg("Reading record deleted.");
        }
    });
    await render();
}
async function initDetail(){
    const id=Number(new URLSearchParams(location.search).get("id"));
    const panel=$("#detail");
    if(!Number.isSafeInteger(id)||id<1){panel.textContent="Invalid book link.";return;}
    try {
        const [book,records]=await Promise.all([api("/books/"+id),api("/reading-records?scope=mine")]);
        const tracked=records.find(r=>r.book_id===id);
        document.title=book.title+" | BookTrack";
        panel.innerHTML='<header class="page-header"><h1>'+escapeHtml(book.title)+'</h1><p>'+
            escapeHtml(book.author)+' · '+escapeHtml(book.genre)+' · '+book.total_pages+' pages</p></header>'+
            (tracked?progressBar(tracked)+'<p class="mt-4"><a class="btn btn-primary" href="progress.html">Update progress</a></p>':
                action("Add to tracker","track",id,"primary"));
        handleActions(panel,async()=>{
            await api("/reading-records","POST",{book_id:id,pages_read:0});
            location.href="progress.html";
        });
    } catch(error){panel.textContent="Book unavailable.";throw error;}
}
async function init(){
    const page=document.body.dataset.page;
    const protectedPage=document.body.dataset.protected==="true";
    const loggedIn=Boolean(sessionStorage.getItem("token") && session());
    if(protectedPage&&!loggedIn){location.replace("login.html");return;}
    if(page==="admin"&&!isAdmin()){location.replace("dashboard.html");return;}
    if((page==="login"||page==="register")&&loggedIn){location.replace(isAdmin()?"admin.html":"dashboard.html");return;}
    setNav();$("main").hidden=false;
    try{
        if(page==="login"||page==="register")initAuth(page);
        else if(page==="dashboard")await initDashboard();
        else if(page==="book")await initDetail();
        else if(page==="books")await initBooks();
        else if(page==="clubs")await initClubs();
        else if(page==="progress")await initReading();
        else if(page==="admin")await initAdmin();
    }catch(error){reportError(error);}
}
document.addEventListener("DOMContentLoaded",init);


# Path Traversal

## What is Path Traversal?

Path traversal (also called directory traversal) is basically when an attacker tricks a web application into accessing files it was never supposed to touch.

Normally, an app should only read files from a specific safe directory. But if the developer gets lazy (which happens a lot), user input gets directly used in file paths… and boom — now the attacker can start walking around the server’s file system like it’s their own house.

And yeah, it’s as bad as it sounds.

With this vulnerability, an attacker can:

- Read sensitive files (most common)
    
- Sometimes write or overwrite files (even worse)
    
- Potentially take full control of the server if things go really wrong
    

## Why this is dangerous (Impact)

This isn’t just “oh cool, I can read a file” — this can escalate fast.

An attacker might get access to:

- Application source code → now they understand how everything works
    
- Credentials → database passwords, API keys, etc.
    
- System files → like `/etc/passwd` on Linux
    
- Config files → which often contain secrets
    

If writing is possible:

- Modify app behavior
    
- Upload malicious scripts
    
- Gain remote code execution (game over)
    

## How it actually works (The core idea)

Let’s break it down with a simple example.

You’ve got a shopping website that shows product images:

```html
<img src="/loadImage?filename=218.png">
```

Seems harmless, right?

Behind the scenes, the server does something like this:

```
/var/www/images/ + filename
```

So if the user requests:

```
filename=218.png
```

The server reads:

```
/var/www/images/218.png
```

All good so far.

## Where things go wrong

The problem starts when the app blindly trusts user input.

An attacker can change the `filename` parameter like this:

```
../../../etc/passwd
```

So now the server builds this path:

```
/var/www/images/../../../etc/passwd
```

And here’s the trick:

`../` means “go up one directory”.

So:

- `/var/www/images/` → go up → `/var/www/`
    
- go up again → `/var/`
    
- go up again → `/`
    

Now we’re at the root of the filesystem.

Final result:

```
/etc/passwd
```

Congrats, the attacker just escaped the intended directory and accessed a system file.


## What is `/etc/passwd` and why should you care?

On Linux systems, `/etc/passwd` contains a list of all users on the system.

It’s not always super sensitive by itself, but:

- It confirms the vulnerability
    
- It helps attackers understand the system
    
- It’s often the first step before deeper attacks
    

Think of it like “Hello World” for path traversal.


## Windows version (same idea, different flavor)

Windows does the exact same thing, just with slightly different syntax.

Both of these work:

- `../`
    
- `..\`
    

Example attack:

```
..\..\..\windows\win.ini
```

So the attacker is now reading:

```
C:\windows\win.ini
```

Different OS, same mistake by the developer.


## Key takeaway (burn this into your brain)

If user input touches file paths without proper validation, it’s probably vulnerable.

And anytime you see something like:

- `file=`
    
- `filename=`
    
- `path=`
    
- `download=`
    

Your brain should immediately go:

“Can I try `../` here?”


## Quick mental model

Normal user:

```
/images/cat.png
```

Attacker:

```
/images/../../../etc/passwd
```

Same endpoint. Completely different outcome.



# Lab 1 : File path traversal, simple case

![](../../../assets/Pasted%20image%2020260408105902.png)

This is the first lab in this portswigger academy  series.


![](../../../assets/Pasted%20image%2020260408110440.png)

As i have discussed in my notes earlier this challenge is about file path traversal. which mean there are files (in our case images) are stored somewhere in the server that we can navigate to see what sensitive information are being stored without proper protection.

First we are going turn on foxy proxy or maybe use the built burp browser, if you don't wanna setup.

![](../../../assets/Pasted%20image%2020260408111524.png)

First turn on the intercept thou.
After opening the browser and refreshing it you will the fetched endpoints here.

The above screen shows that by default burp does not show images and other files so you should turn it on by clicking the Filter settings.


![](../../../assets/Pasted%20image%2020260408111817.png)

Next we should send the one of the images that starts filename.. to the repeater.

we first send it to the repeater can see this screen.

![](../../../assets/Pasted%20image%2020260408112152.png)

Next we will modify the payload to **/etc/passwd** 
- **/etc/passwd**  this command is used in linux OS or server to view someones password 
- for windows it looks like this **C:\windows\win.ini**

But this showed nothing because usually the etc password could be stored inside layered of directories so we should navigate till we reach the exact location where its stored

![](../../../assets/Pasted%20image%2020260408112520.png)

So we added ../../../ layers or this characters to help us navigate to the exact location where the credentials were stored.

As you can see it returned with the credentials we should not view hence path traversal Vulnerability.

![](../../../assets/Pasted%20image%2020260408112818.png)

As you can see the screen we have solved this lab!

## What is access control?


# Access Control

## Overview
Access control is about determining what actions a user is allowed to perform after they are authenticated.

## Core Concepts

- Authentication → verifies identity (who you are)
- Session Management → keeps track of the user across multiple HTTP requests
- Access Control (Authorization) → determines what actions the user can perform

## Important Concept: HTTP is Stateless

- Each request is independent
- Server does not remember users by default

## Sessions & Subsequent Requests

- After login, server creates a session
- A session ID is stored in a cookie
- Every request includes this session ID
- Server uses it to identify the user

## Security Impact

If session or access control is weak:
- Session hijacking
- Unauthorized actions
- Privilege escalation

## Key Takeaway
Authentication proves identity, sessions maintain identity, and access control enforces permissions.

## What is Vertical privilege escalation

This type of privilege escalation actually occurs when a regular user gains administrative rights hence can you operations like deleting other users accounts and more. 

## Unprotected functionality

in its basic form this type of privilege escalations occur when the application could not enforce protection sensitive functionality like administrative rights.

for example the website might host sensitive data in the following url.

`https://insecure-website.com/admin`

This shows that any other user can access it and often some other sensitive information might be stores this this common url. 

`https://insecure-website.com/robots.txt`

- `robots.txt` are one of the most common place to define what or what not to look on the website when the SEO tries to read or scrap the website. This might be good for website because it stops the SEO(Search Engines optimization) to not look into private data but it never stops humans thou. 
- Even if there is no information leaked inside the `robots.txt` there will always another option which is brute-force with crafted wordlists. 


## Lab 2 : Unprotected admin functionality

![](../../../assets/Pasted%20image%2020260430114806.png)

This Challenge describes that the lab have unprotected admin panel which implies that we can get vertical privilege escalation and perform whatever the admin could, in our case deleting user carlos.

The first thing to do is that to look in `robots.txt` url and as you can see the image down below we found a leak.
 - `Disallow: /administrator-panel` The Disallow command allows the SEO to not crawl the site but for human user it revealed something it should not be revealing which the admin page and there was role check every user just navigate at that url and go bananas. 

![](../../../assets/Pasted%20image%2020260430115140.png)

- as you can see down below once i navigated to the leaked url that i found in the `robots.txt`, i get to see the actual admin page which should not be possible if it was protected. 

![](../../../assets/Pasted%20image%2020260430115341.png)

- since our challenge was to delete carlos i did that and it worked and solved the challenge as you can see down below.

![](../../../assets/Pasted%20image%2020260430115559.png)

bye bye carlos 


## Unprotected functionality - Continued

In some cases, sensitive functionality is concealed by giving it a less predictable URL. This is an example of so-called **"security by obscurity"**. However, hiding sensitive functionality does not provide effective access control because users might discover the obfuscated URL in a number of ways.

Imagine an application that hosts administrative functions at the following URL:

`https://insecure-website.com/administrator-panel-yb556`

This might not be directly guessable by an attacker. However, the application might still leak the URL to users. The URL might be disclosed in JavaScript that constructs the user interface based on the user's role:
```
<script>

var isAdmin = false; 
if (isAdmin) { 
...
var adminPanelTag = document.createElement('a'); adminPanelTag.setAttribute('href', 'https://insecure-website.com/administrator-panel-yb556'); adminPanelTag.innerText = 'Admin panel'; ... } 

</script>
```
`
This script adds a link to the user's UI if they are an admin user. However, the script containing the URL is visible to all users regardless of their role.

## Lab 3 : Unprotected admin functionality with unpredictable URL

![](../../../assets/Pasted%20image%2020260430122336.png)

This challenge is basically similar to the previous challenge but instead of leaking the information in the `robots.txt` or have guessable url, this one expose it the frontend or basically we can inspect the page see where the admin page is located. 

![](../../../assets/Pasted%20image%2020260430123041.png)

As you can see down below the code leaked some information.
first is checks if the user is admin or not and if its it will kinda generate some weird character after `admin-` hence making it hard to brute force or guess. 
while this is good idea at some degree but hard coding it like this is kinda mid thou coz anyone can see and abuse it.

![](../../../assets/Pasted%20image%2020260430123223.png)

so i found the hardcoded url to the admin page and i pasted it in the url and bam got the admin page.

![](../../../assets/Pasted%20image%2020260430123337.png)

since again our goal is to delete carlos again, we had to let go carlos 

![](../../../assets/Pasted%20image%2020260430123443.png)

Moral of the story use proper protection.


## Parameter-based access control methods

## Concept
The application stores user roles or privileges in user-controllable parameters like cookies, URL parameters, or hidden fields, and uses them to make access control decisions.

## How It Works
1. User logs in normally
2. Server assigns role (e.g., user/admin)
3. Role is stored in a client-controllable location
4. Server trusts this value for authorization decisions

## Example
https://site.com/home?role=admin

OR

Cookie: role=admin

## Why It's Vulnerable
- Client-side data can be modified
- Server incorrectly trusts user-controlled input
- No server-side verification of privileges

## Attack Method
- Intercept request
- Modify role parameter (user → admin)
- Access restricted functionality

## Key Insight
Never trust data from the client for authorization decisions.

## Lab 3 : User role controlled by request parameter

![](../../../assets/Pasted%20image%2020260430133735.png)

This challenge is rather a bit different because it does not involve url guessing and finding where the cookie is stored and changing the parameters but again it is access control problem.

![](../../../assets/Pasted%20image%2020260430134209.png)

we enter the provided credential wiener:peter

![](../../../assets/Pasted%20image%2020260430134324.png)

we will be presented with this interface and our goal is to reveal the admin page by modifying the cookie that decides the roles after login.

![](../../../assets/Pasted%20image%2020260430141628.png)

I am using foxy proxy for this challenge but burp built in browser will work as well.
we see the request made by the user wiener( highlighted in green). 

When we the request below the `admin=flase` for the user wiener which means that user is not a admin.
we will send to repeater to modify and the parameter to true.


![](../../../assets/Pasted%20image%2020260430140651.png)

- we can use burp or dev tools for this but i am just using both at a time for this challenge to visualize it better.
- On the left side you see down below in the dev tool i set the cookie for the admin true and refreshed the page and it revealed the admin panel as you can see down below.
- On the right side i doing the exact same thing in burp. i modified the cookie, i set the admin parameter to be true, as its highlighted in pink on the image. i sent the request and it returned 200 status code, which mean it worked. I searched down below and it showed that i am an admin but since the screen was collapsed it was not possible to show that.


![](../../../assets/Pasted%20image%2020260430140805.png)

As you can see highlighted in pink that the admin panel became visible to us. and we get to delete carlos again since the challenge Says we should delete carlos. sup with carlos thou he is being canceled a lot.

![](../../../assets/Pasted%20image%2020260430140849.png)

so just like that we gained the admin panel.

The takeway in this challenge is that we should not verify the roles of any user in the client side since it is visible to anyone with the right tools. we should always implement access control on the server not the client side.



# Horizontal Privilege Escalation

## Definition
Occurs when a user accesses another user’s data or functionality at the same privilege level.

## Example
GET /myaccount?id=123 → change to → id=124

## Root Cause
- Application trusts user-controlled input
- No verification of resource ownership

## IDOR (Insecure Direct Object Reference)
- Direct use of user input to access objects
- No proper access control checks

## Attack Steps
1. Identify parameter (id, userId, etc.)
2. Modify value
3. Observe response

## Non-Predictable IDs
- Apps may use GUIDs/UUIDs
- Harder to guess but can be leaked elsewhere

## Key Takeaway
Always verify that the user is authorized to access the requested resource.

## Lab 4 : User ID controlled by request parameter, with unpredictable user IDs

![](../../../assets/Pasted%20image%2020260501065547.png)

Here in this challenge the user ID can not be guessed since it being generated by GUID but the id is leaked in some of the posts by carlos.

![](../../../assets/Pasted%20image%2020260501065814.png)

First we need to log in with the credentials provided `wiener : peter`

![](../../../assets/Pasted%20image%2020260501071300.png)

The next step is to find the post that carlos posted since our target is to find carlos ID.
As its shown in the image above first we need to click carlos and then in our burp highlighted in yellow color is the request generated when we click carlos.

As you can you see down below inside burp the id is revealed but that should not suppose to happen.

![](../../../assets/Pasted%20image%2020260501071839.png)

Then we went to our account and refresh and we got another request highlighted in Aqua or light blue color. 

as you can see down the request highlighted in blue, that is our id but we send it to repeater and then replace it with carlos id.

![](../../../assets/Pasted%20image%2020260501072306.png)

After we sent to repeater, we swapped our ID with carlos and sent the request and then as you can see it returned 200 status code ( even thou it is not visible here) but i searched with the name carlos and we got the API key.

![](../../../assets/Pasted%20image%2020260501072408.png)

Finally i submitted the API key and solved the issue.

## Takeaway

This Challenge is sort of different from the previous ones because it access similar level access role hence Horizontal privilege escalation. While the methods are kinda similar but instead of getting admin rights and performing another operations rather it focuses exploiting or stealing API keys of similar level user.

## Lab 5 : User ID controlled by request parameter with password disclosure

![](../../../assets/Pasted%20image%2020260528040450.png)

This challenge basically have client side masked password it broken access control. 

We can solve this challenge with burp only the by viewing the source page we will see both methods. 

## Method 1 (Browser)

We first login with given credentials ``wiener:peter``
the ID parameter will be showing the user wiener first but change it to Administator. 

![](../../../assets/Pasted%20image%2020260528041005.png)

Next step would be viewing the source page of the site. 

![](../../../assets/Pasted%20image%2020260528041350.png)

so the next step is just logging as admin with the password the client leaked.

## Method 2 Using Burp

![](../../../assets/Pasted%20image%2020260528041838.png)

Its similar step here as well. we will intercept the request when the user (wiener) logs in and send the same request to repeater to change the ID parameter to view the pass.

![](../../../assets/Pasted%20image%2020260528042243.png)

After we modified the ID parameter and send it, we found the same password. The next step would be logging in as an Admin and delete the user Carlos to complete the challenge.

![](../../../assets/Pasted%20image%2020260528042847.png)

Now we are in the admin panel so our target is to ka boom Carlos

![](../../../assets/Pasted%20image%2020260528042939.png)

As you can see Deleted Carlos and Solved the Lab.

# Authentication Vulnerabilities

Authentication vulnerabilities are security weaknesses that happen during the process of verifying a user's identity. These vulnerabilities are usually very serious because authentication is directly connected to account access and sensitive functionality.

If an attacker successfully exploits an authentication vulnerability, they may gain access to user accounts, private information, or administrative features. In many cases, this can also lead to further attacks inside the application.

In this section, I learned about:

- Common authentication mechanisms used by websites
    
- Weaknesses found in authentication systems
    
- Vulnerabilities caused by poor implementation
    
- Different methods attackers use to bypass authentication
    
- Ways to make authentication systems more secure
    

## Authentication vs Authorization

Authentication and authorization are related, but they are not the same thing.

### Authentication

Authentication is the process of verifying whether a user is really who they claim to be.

Example:  
If someone logs in using the username `Carlos123`, authentication checks whether that person actually owns the account.

### Authorization

Authorization determines what an authenticated user is allowed to do inside the application.

Example:  
After Carlos123 successfully logs in, authorization decides whether the user can:

- View sensitive data
    
- Access admin pages
    
- Modify other users' accounts
    
- Delete resources
    

In short:

- Authentication = proving identity
    
- Authorization = controlling permissions
    

# Brute-Force Attacks

A brute-force attack is a method where attackers repeatedly try different username and password combinations until they find valid credentials.

These attacks are usually automated using tools and wordlists, allowing attackers to send a large number of login attempts very quickly.

Brute-force attacks are not always random. Attackers often use logic, common password patterns, leaked credentials, or publicly available information to make smarter guesses. This makes the attack more effective and reduces the time needed to find valid credentials.

Applications that rely only on username and password authentication can become highly vulnerable if they do not implement proper brute-force protections.

## Brute-Forcing Passwords

The difficulty of brute-forcing a password depends on how strong the password is.

Many websites use password policies to force users to create stronger passwords. These policies often require:

- A minimum password length
    
- Uppercase and lowercase letters
    
- Numbers
    
- Special characters
    

Even though these rules improve password strength, users often create predictable passwords so they can still remember them.

Examples:

- `mypassword` becomes `Mypassword1!`
    
- `password123` becomes `P@ssword123`
    
- `hello123` becomes `Hello123!`
    

Users also tend to make small changes when forced to update passwords regularly.

Examples:

- `Mypassword1!` becomes `Mypassword2!`
    
- `Winter2024!` becomes `Winter2025!`
    

Because human behavior is predictable, attackers can create more targeted and efficient brute-force attacks instead of trying every possible character combination.

# Username Enumeration

Username enumeration happens when an application reveals whether a username exists based on differences in its responses or behavior.

This usually occurs on:

- Login pages
    
- Registration forms
    
- Password reset pages
    

For example:

- Entering a valid username with the wrong password may return:  
    `Incorrect password`
    
- Entering an invalid username may return:  
    `User does not exist`
    

These different responses help attackers identify valid usernames.

Registration forms can also expose usernames if they display messages like:  
`This username is already taken`

Username enumeration makes brute-force attacks easier because attackers no longer need to guess both usernames and passwords. They can first collect valid usernames and then focus only on guessing passwords.


## Lab 6 : Username enumeration via different responses

## Method 1 Using Burp 

![](../../../assets/Pasted%20image%2020260529090147.png)

This Challenge involves enumerating usernames and passwords.

![](../../../assets/Pasted%20image%2020260529090303.png)

First we access the page as you can see it above.

![](../../../assets/Pasted%20image%2020260529090505.png)

I inserted dummy username and password to test and capture the request. so in this stage we just send it to intruder to the bruteforce from the list of usernames and passwords that were given.
After sending it to burp intruder we shall add the username and then start the attack.

![](../../../assets/Pasted%20image%2020260529090646.png)

If you are going to use the community version of burp like me it is gonna take a minute and not ideal for large list of enumerations but since this very small list its okay. Another alternative would be using `FFUF` or `Turbo intruder` in burp extension.

As you can see above we found a username that is highlighted and we know that because the length of that particular username is higher than the rest. 

![](../../../assets/Pasted%20image%2020260529091032.png)

here we replace the dummy username with the real username we found in the intruder and then add (We select the password and click the add button above to mark it for bruteforcing). Then we practically wait until we found the pass.

![](../../../assets/Pasted%20image%2020260529091203.png)

For the Password we don't see the length of the pass rather we check unique status code. In our case we are looking for re direct status code `302`, this would basically imply that we logged in.


![](../../../assets/Pasted%20image%2020260529091246.png)

Just like that we Solved the Lab.

## Method 2 Using FFUF

I gotta Admit i used burp to get the request and copy it as a curl command

```
curl --path-as-is -i -s -k -X $'POST' \
    -H $'Host: 0a960010049904e4803fbc17002f00b1.web-security-academy.net' -H $'User-Agent: Mozilla/5.0 (X11; Linux x86_64; rv:140.0) Gecko/20100101 Firefox/140.0' -H $'Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8' -H $'Accept-Language: en-US,en;q=0.5' -H $'Accept-Encoding: gzip, deflate, br' -H $'Content-Type: application/x-www-form-urlencoded' -H $'Content-Length: 35' -H $'Origin: https://0a960010049904e4803fbc17002f00b1.web-security-academy.net' -H $'Referer: https://0a960010049904e4803fbc17002f00b1.web-security-academy.net/login' -H $'Upgrade-Insecure-Requests: 1' -H $'Sec-Fetch-Dest: document' -H $'Sec-Fetch-Mode: navigate' -H $'Sec-Fetch-Site: same-origin' -H $'Sec-Fetch-User: ?1' -H $'Priority: u=0, i' -H $'Te: trailers' \
    -b $'session=onsmS5FfxmwuHqwPQzrlJVTXCnYJOgfF' \
    --data-binary $'username=username&password=password' \
    $'https://0a960010049904e4803fbc17002f00b1.web-security-academy.net/login'
```

I got this curl command but we need to transform it into FFUF Format and this where AI comes in. 

# Understanding the ffuf Command

```bash
ffuf -w usernames.txt \
-u https://target.com/login \
-X POST \
-H "Content-Type: application/x-www-form-urlencoded" \
-b "session=YOURSESSION" \
-d "username=FUZZ&password=password" \
-fs 2000
```

## `ffuf`

Starts the ffuf fuzzing tool.

## `-w usernames.txt`

Uses `usernames.txt` as the wordlist.

Each line replaces the `FUZZ` keyword.

Example:

```text
admin
carlos
guest
```


## `-u`

Specifies the target URL.

```bash
-u https://target.com/login
```

## `-X POST`

Uses the `POST` request method.

Login forms usually use POST instead of GET.

## `-H`

Adds HTTP headers.

```bash
-H "Content-Type: application/x-www-form-urlencoded"
```

Tells the server the request contains form data.

## `-b`

Sends cookies.

```bash
-b "session=YOURSESSION"
```

Useful when the application requires a valid session.

## `-d`

Sends POST data.

```bash
-d "username=FUZZ&password=password"
```

`FUZZ` gets replaced with usernames from the wordlist.

Example generated request:

```text
username=carlos&password=password
```


## `-fs 2000`

Filters responses by size.

```bash
-fs 2000
```

Hides responses that are exactly `2000` bytes.

Useful because invalid usernames often return the same response size while valid usernames return a different one.

# What This Command Does

This command:

- reads usernames from a wordlist
    
- sends POST login requests
    
- fuzzes the username field
    
- keeps the password fixed
    
- includes a session cookie
    
- filters normal responses
    
- shows only interesting results

I copied the given username and saved it as username.txt

![](../../../assets/Pasted%20image%2020260529095157.png)

`NOTE` The reason i got new username is because i had to access the lab again and that changes the username and password every time. 

To find the pass we run the same command except we fuzz for the pass.
```
ffuf -w passwords.txt \
-u https://0afd00d504b876e981c225a500b600c4.web-security-academy.net/login \
-X POST \
-H "Content-Type: application/x-www-form-urlencoded" \
-b "session=9pkKc1wOoHc3nzEuvf5XnV1oZ2cUN3gB" \
-d "username=albuquerque&password=FUZZ"
```

You might see different username here in the command and that is because the sessions are keep timing out so i had to do it agian but the commands and flow is similar.

![](../../../assets/Pasted%20image%2020260529101130.png)

Here we see 302 status code which means redirect and all the other status codes are also different so from that we understand that `mom` is the pass.

![](../../../assets/Pasted%20image%2020260529101241.png)

Just like that we solved the lab.


## Final Thought

While Community Version of Burp is really good for many things but it has some limitations especially when it comes to bruteforcing usernames and passwords and to go around that, we can user Burp Extensions or other tools like FFUF.


# Lab Bypassing Two-Factor Authentication

Sometimes two-factor authentication isn’t implemented properly, and that can lead to ways of bypassing it completely.

In some systems, login happens in two steps. First, you enter your password, and then you’re asked to provide a verification code on a separate page. The problem is that after the password step, the system may already treat the user as partially authenticated.

This means the user might technically reach a “logged in” state before completing the second step.

Because of this, it’s important to test whether the application actually enforces the second factor correctly. For example, you can try accessing pages that should only be available after full login, right after completing the first step.

In some cases, the application doesn’t properly verify that the second authentication step was completed, which can allow users to skip the verification code entirely and still access protected areas.


## Lab 7 : 2FA simple bypass

![](../../../assets/Pasted%20image%2020260529102858.png)

This very simple challenge honestly.

Here what i wanna say is they kinda instruct you to log in as ``wiener:peter`` so that you can view your OPT in the email client but i still don't get why that is needed but i think it is to show the url issue.

Anyways secondly we log in ``carlos:montoya``

![](../../../assets/Pasted%20image%2020260529103507.png)

We first login we see the url `/login2`

![](../../../assets/Pasted%20image%2020260529103700.png)

Practically the challenge is to bypass the 2FA. This show common mistakes that happen in the websites. The user is in the logged in state but he/she has to input the OTP codes to complete the process but even after a login the system should check against the code or in our case url because we managed to by pass the OTP process by simply changing the url to my-account. The system should redirect to /my-account if only if after the OPT is inserted. 

![](../../../assets/Pasted%20image%2020260529103823.png)

As you can see we completed the Lab. 


# What is SSRF?

Server-Side Request Forgery (SSRF) is a web security vulnerability that allows an attacker to make the server send requests to locations that it was never intended to access.

Instead of sending requests directly, the attacker tricks the vulnerable application into making the request on their behalf.

In many cases, SSRF is used to access internal services that are not exposed to the internet. Since the request comes from the server itself, it may be able to reach internal systems that an external attacker normally couldn't access.

SSRF can also be used to make requests to external servers controlled by the attacker, which may expose sensitive information such as API keys, authentication tokens, or other confidential data.

# SSRF Attacks Against the Server

One common type of SSRF attack is when an attacker tricks the application into sending a request back to its own server. This is usually done by changing a URL parameter so that it points to the server's loopback address, such as:

```text
127.0.0.1
```

or

```text
localhost
```

Both of these refer to the local machine that is running the application.

## Example

Imagine an online shopping website that checks whether a product is in stock. When a user clicks **Check Stock**, the application sends a request to a back-end API.

Original request:

```http
POST /product/stock

stockApi=http://stock.weliketoshop.net:8080/product/stock/check?productId=6&storeId=1
```

The server reads the `stockApi` parameter, sends a request to that URL, and returns the stock information to the user.

If the application doesn't validate the URL properly, an attacker can change it to:

```http
stockApi=http://localhost/admin
```

Instead of checking the stock API, the server now makes a request to its own `/admin` page and returns the response to the attacker.

## Why Does This Work?

Normally, an attacker cannot access `/admin` because it requires authentication or is restricted.

However, when the request comes from the server itself (`localhost`), many applications treat it as a trusted request and skip some security checks. As a result, the attacker may gain access to administrative functionality that would normally be blocked.

## Why Do Applications Trust Local Requests?

There are several reasons why applications may trust requests coming from the local machine:

- Access control may be handled by another component (such as a reverse proxy or firewall). Requests originating from the server can bypass these checks.
    
- Some applications allow local administrative access without requiring authentication for emergency recovery purposes.
    
- The admin interface may run on a different port and only be accessible from the local machine.
    

## Key Takeaway

SSRF becomes especially dangerous when the server trusts requests made from `localhost` or `127.0.0.1`. By abusing this trust, an attacker may access internal services, bypass security controls, or gain administrative access that should never be exposed externally.

## Lab 8: Basic SSRF against the local server

The objective of this lab is to trick the server into sending a request to its own loopback address (`localhost` / `127.0.0.1`), bypassing access controls on the admin interface so we can delete the user `carlos`.

### 1. Intercepting the Stock Check Request

On a product page, clicking **Check stock** triggers a `POST /product/stock` request containing a URL-encoded `stockApi` body parameter:

```http
stockApi=http%3A%2F%2Fstock.weliketoshop.net%3A8080%2Fproduct%2Fstock%2Fcheck%3FproductId%3D1%26storeId%3D1
```

In Burp Suite, you can view the decoded parameter in the **Inspector** panel (or select it and press `Ctrl+Shift+U` to URL-decode it; note that `Ctrl+U` URL-encodes). Send this request to **Repeater** (`Ctrl+R`).

![](../../../assets/Pasted%20image%2020261201111624.png)

### 2. Accessing the Admin Panel via SSRF

In **Repeater**, replace the `stockApi` parameter value with `http://localhost/admin`:

```http
stockApi=http://localhost/admin
```

Because `localhost` resolves to the server's loopback address (`127.0.0.1`), the server sends the request to itself. Since the admin interface trusts requests originating from loopback, the server returns the admin page—rendered in Burp's **Render** tab showing the `wiener` and `carlos` accounts along with their **Delete** links.

![](../../../assets/Pasted%20image%2020261201111814.png)

### 3. Why Direct Deletion Fails

If we try to open the admin link or delete `carlos` directly from the browser instead of going through `stockApi`, the server blocks the request with:

> `Admin interface only available if logged in as an administrator, or if requested from loopback`

This happens because direct requests come from our external client rather than the server's loopback interface, and we are not logged in as an administrator. To delete `carlos`, the delete action must also be triggered through the SSRF vulnerability.

![](../../../assets/Pasted%20image%2020261201113323.png)

### 4. Deleting `carlos` via SSRF

From the admin page response (where the delete target is `/admin/delete?username=carlos`), update `stockApi` in **Repeater** to target that endpoint:

```http
stockApi=http://localhost/admin/delete?username=carlos
```

Here, `/admin/delete` is the endpoint path and `username=carlos` is the query parameter specifying which user to delete. Sending this request causes the server to issue the delete request to itself over loopback, returning `HTTP/2 302 Found` (`Location: /admin`), deleting `carlos`, and solving the lab.

![](../../../assets/Pasted%20image%2020261201113449.png)


# SSRF Attacks Against Other Back-End Systems

SSRF isn't limited to targeting the server itself (`localhost` / `127.0.0.1`). Many web applications also communicate with other internal back-end services on private IP addresses (like `192.168.x.x` or `10.x.x.x`) that aren't directly reachable from the internet.

Because these internal services rely on the network boundary to keep outsiders out, they often have weaker security. In many cases, they expose admin panels or sensitive features without requiring authentication, assuming anyone who can reach them is already on the trusted internal network.

## Example

Using the same stock-check example from earlier, suppose an internal admin panel is running on another machine at `http://192.168.0.68/admin`. An external user can't browse to that IP directly, but by changing the `stockApi` parameter, they can make the web server fetch it for them:

```http
POST /product/stock HTTP/1.1
Content-Type: application/x-www-form-urlencoded

stockApi=http://192.168.0.68/admin
```

The vulnerable server sends the request across the internal network to `192.168.0.68/admin` and returns the admin interface in its response.


## Lab 9: Basic SSRF against another back-end system

The goal of this lab is the same as before: remove the user `carlos` through the admin interface. This time, instead of running on `localhost`, the admin panel lives on an internal server somewhere in the `192.168.0.x` subnet on port `8080`, so we first need to find its IP address.

### 1. Testing the Stock Check Endpoint in Repeater

Just like in the previous lab, clicking **Check stock** sends a `POST /product/stock` request with a `stockApi` URL parameter. Sending that request to **Repeater** (`Ctrl+R`) and changing `stockApi` to `http://192.168.0.1:8080/admin` returns `HTTP/2 400 Bad Request` (`"Missing parameter"`). Testing every address from `.1` to `.255` manually in Repeater would take too long, so we can automate it with Burp Intruder.

![](../../../assets/Pasted%20image%2020261201123348.png)

### 2. Finding the Internal IP with Burp Intruder

Send the request to **Intruder** (`Ctrl+I`) using **Sniper** mode. Click **Clear §** to remove the default markers, then highlight only the last octet of the IP and click **Add §** so it reads:

```http
stockApi=http://192.168.0.§1§:8080/admin
```

In the **Payloads** tab, set **Payload type** to **Numbers**, keep **Sequential**, set **From** `1` **To** `255` with **Step** `1`, and start the Intruder run.

![](../../../assets/Pasted%20image%2020261201145032.png)

### 3. Identifying the Admin Host

Once the run finishes, sort the results by **Status code**. Almost every IP returns `400` or `500`, except entry `31`, which returns `200` (length `3376`). Checking that request confirms the admin interface is hosted at `http://192.168.0.31:8080/admin`. Send this request back to **Repeater**.

![](../../../assets/Pasted%20image%2020261201145110.png)

### 4. Removing `carlos` via Repeater

In **Repeater**, update `stockApi` to include the delete endpoint `/admin/delete` and the `username=carlos` query parameter:

```http
stockApi=http://192.168.0.31:8080/admin/delete?username=carlos
```

Sending the request returns `HTTP/2 302 Found` with `Location: http://192.168.0.31:8080/admin`.

![](../../../assets/Pasted%20image%2020261201145206.png)

Refreshing the lab page confirms `carlos` has been removed and the lab is solved.

![](../../../assets/Pasted%20image%2020261201150745.png)


## What are file upload vulnerabilities?

File upload vulnerabilities are when a web server allows users to upload files to its filesystem without sufficiently validating things like their name, type, contents, or size. Failing to properly enforce restrictions on these could mean that even a basic image upload function can be used to upload arbitrary and potentially dangerous files instead. This could even include server-side script files that enable remote code execution.

In some cases, the act of uploading the file is in itself enough to cause damage. Other attacks may involve a follow-up HTTP request for the file, typically to trigger its execution by the server.

## How do file upload vulnerabilities arise?

Given the fairly obvious dangers, it's rare for websites in the wild to have no restrictions whatsoever on which files users are allowed to upload. More commonly, developers implement what they believe to be robust validation that is either inherently flawed or can be easily bypassed.

For example, they may attempt to blacklist dangerous file types, but fail to account for parsing discrepancies when checking the file extensions. As with any blacklist, it's also easy to accidentally omit more obscure file types that may still be dangerous.

In other cases, the website may attempt to check the file type by verifying properties that can be easily manipulated by an attacker using tools like Burp Proxy or Repeater.

Ultimately, even robust validation measures may be applied inconsistently across the network of hosts and directories that form the website, resulting in discrepancies that can be exploited.

## Exploiting unrestricted file uploads to deploy a web shell

From a security perspective, the worst possible scenario is when a website allows you to upload server-side scripts, such as PHP, Java, or Python files, and is also configured to execute them as code. This makes it trivial to create your own web shell on the server.

#### Web shell

A web shell is a malicious script that enables an attacker to execute arbitrary commands on a remote web server simply by sending HTTP requests to the right endpoint.

If you're able to successfully upload a web shell, you effectively have full control over the server. This means you can read and write arbitrary files, exfiltrate sensitive data, even use the server to pivot attacks against both internal infrastructure and other servers outside the network. For example, the following PHP one-liner could be used to read arbitrary files from the server's filesystem:

`<?php echo file_get_contents('/path/to/target/file'); ?>`

Once uploaded, sending a request for this malicious file will return the target file's contents in the response.

A more versatile web shell may look something like this:

`<?php echo system($_GET['command']); ?>`

This script enables you to pass an arbitrary system command via a query parameter as follows:

`GET /example/exploit.php?command=id HTTP/1.1`


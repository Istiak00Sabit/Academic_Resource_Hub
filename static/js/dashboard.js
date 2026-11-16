document.addEventListener("DOMContentLoaded", loadLatest);

async function loadLatest(){

    const response = await fetch("/api/resources");

    const data = await response.json();

    let html="";

    data.slice(0,5).forEach(resource=>{

        html+=`

        <tr>

            <td>

                ${resource.course_code}

                <br>

                <small>${resource.course_title}</small>

            </td>

            <td>${resource.resource_type}</td>

            <td>

                ${resource.exam_type}

                ${resource.exam_year}

            </td>

            <td>

                ${resource.uploaded_by_name}

            </td>

            <td>

                ${resource.upload_date}

            </td>

            <td>

                <a

                class="btn btn-success btn-sm"

                href="/uploads/${resource.file_url}">

                Download

                </a>

            </td>

        </tr>

        `;

    });

    document.getElementById("latestResources").innerHTML=html;

}
// app/static/js/reports_init.js
$(document).ready(function() {

    const tableId = "#fee-challan-table";
    let rawData = [];   
    let dataTable = null;

    
    function initTable() {
        if ($.fn.DataTable.isDataTable(tableId)) {
            $(tableId).DataTable().destroy();
            $(tableId + " tbody").empty();
        }

        dataTable = $(tableId).DataTable({
            processing: true,
            serverSide: true,
            ajax: {
                url: "/report/api/fee_challan",
                type: "GET",
                data: function(d) {
                    d.from_date = $("#from_date").val();
                    d.to_date = $("#to_date").val();
                },
                dataSrc: function(json) {
                    rawData = json.data || [];
                    console.log("Data fetched:", json);
                    return rawData;
                }
            },
            columns: [
                { data: "Branch_Code" },
                { data: "Fee_Challan_No" },
                { data: "semester" },
                { data: "Collection_Date" },
                { data: "Amount" },
                { data: "Roll_No" },
                { data: "Name" },
                { data: "Campus_Desc" },
                { data: "Department_Desc" },
                { data: "Program_Desc" },
                { data: "ID" },
                
                { data: "Bank" },
                
                { data: "ScrolFor" },
                { data: "Faculty_Desc" },
                { data: "Session_Desc" }
            ],

            pageLength: 50,
            lengthMenu: [[10, 25, 50, 100, 200, -1],[10, 25, 50, 100, 200, "All"]],
            pagingType: "full_numbers",
            searching: false,
            language: {
                processing: "Loading...",
                emptyTable: "No data found"
            }
        });
    }


    $("#filterBtn").click(function() {
        console.log("Loading data...");
        initTable();
        $("#searchInput").val(''); 
    });

    $("#searchInput").on("keyup", function() {
        const term = $(this).val().toLowerCase().trim();

        if (!dataTable) return;

        if (term === "") {
        
            if ($.fn.DataTable.isDataTable(tableId)) {
                $(tableId).DataTable().destroy();
                $(tableId + " tbody").empty();
            }
            dataTable = $(tableId).DataTable({
                data: rawData,
                columns: [
                { data: "Branch_Code" },
                { data: "Fee_Challan_No" },
                { data: "semester" },
                { data: "Collection_Date" },
                { data: "Amount" },
                { data: "Roll_No" },
                { data: "Name" },
                { data: "Campus_Desc" },
                { data: "Department_Desc" },
                { data: "Program_Desc" },
                { data: "ID" },
                
                { data: "Bank" },
                
                { data: "ScrolFor" },
                { data: "Faculty_Desc" },
                { data: "Session_Desc" }
            ],

                pageLength: 50,
                lengthMenu: [[10, 25, 50, 100, 200, -1],[10, 25, 50, 100, 200, "All"]],
                pagingType: "full_numbers",
                searching: false,
                language: {
                    emptyTable: "No data found"
                }
            });
            console.log("Search cleared, showing all", rawData.length, "rows");
            return;
        }

        const filtered = rawData.filter(row =>
            Object.values(row).some(val => String(val).toLowerCase().includes(term))
        );

      
        if ($.fn.DataTable.isDataTable(tableId)) {
            $(tableId).DataTable().destroy();
            $(tableId + " tbody").empty();
        }
        dataTable = $(tableId).DataTable({
            data: filtered,
            columns: [
                { data: "Branch_Code" },
                { data: "Fee_Challan_No" },
                { data: "semester" },
                { data: "Collection_Date" },
                { data: "Amount" },
                { data: "Roll_No" },
                { data: "Name" },
                { data: "Campus_Desc" },
                { data: "Department_Desc" },
                { data: "Program_Desc" },
                { data: "ID" },
                
                { data: "Bank" },
                
                { data: "ScrolFor" },
                { data: "Faculty_Desc" },
                { data: "Session_Desc" }
            ],

            pageLength: 50,
            lengthMenu: [[10, 25, 50, 100, 200, -1],[10, 25, 50, 100, 200, "All"]],
            pagingType: "full_numbers",
            searching: false,
            language: {
                emptyTable: "No data found"
            }
        });

        console.log(`Search term: "${term}", matched rows: ${filtered.length}`);
    });

    $(document).ready(function() {
    

    function handleDownload(btnId, format, extension, mimeType) {
        $(btnId).click(function() {
            const fromDate = $("#from_date").val();
            const toDate = $("#to_date").val();

            if (!fromDate || !toDate) {
                alert("Please select both From Date and To Date.");
                return;
            }

         
            const btn = $(this);
            const originalText = btn.html();
            btn.prop('disabled', true).html(`<i class="fa fa-spinner fa-spin"></i> Downloading...`);

  
            const url = `/report/api/fee_challan/${format}?from_date=${fromDate}&to_date=${toDate}`;

         
            fetch(url)
                .then(response => {
                    if (!response.ok) {
                        return response.json().then(err => { throw new Error(err.error || "Download failed"); });
                    }
                    return response.blob();
                })
                .then(blob => {
                    
                    const link = document.createElement('a');
                    link.href = window.URL.createObjectURL(blob);
                    
                 
                    link.download = `Fee_Challan_Report_${fromDate}_${toDate}.${extension}`;
                    
                    document.body.appendChild(link);
                    link.click();
                    link.remove();
                    window.URL.revokeObjectURL(link.href);
                })
                .catch(err => {
                    console.error(`${format.toUpperCase()} export error:`, err);
                    alert(`Failed to generate ${format.toUpperCase()}: ${err.message}`);
                })
                .finally(() => {
                  
                    btn.prop('disabled', false).html(originalText);
                });
        });
    }


    handleDownload("#exportPdfBtn", "pdf", "pdf");
    handleDownload("#exportExcelBtn", "excel", "xlsx");
    handleDownload("#exportCsvBtn", "csv", "csv");

});
});
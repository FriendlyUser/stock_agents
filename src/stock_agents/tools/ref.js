function readEmailsFromLast24Hours() {
    var sender = 'alerts@rbcdi.rbc.com';
    
    // Use Gmail search query to find emails from the sender within the last day
    var query = 'from:' + sender + ' newer_than:1d';
    var threads = GmailApp.search(query);
  
    var analyzeChunks = [];    // Array to hold chunks of combined messages
    var currentChunk = '';     // Temporary variable to build up a chunk
    var maxChunkSize = 60000;  // Maximum characters per chunk
  
    // Define markers for cleaning
    var startMarker = "To: <DAVIDLI012345@gmail.com>";
    var endMarker = "Copyright 20";
    const scriptProperties = PropertiesService.getScriptProperties();
    // Loop through each thread
    for (var i = 0; i < threads.length; i++) {
      var messages = threads[i].getMessages();
      
      for (var j = 0; j < messages.length; j++) {
        var message = messages[j];
        var subject = message.getSubject();
        var body = message.getPlainBody();
  
        // Remove everything before the startMarker, if present
        var startIndex = body.indexOf(startMarker);
        if (startIndex !== -1) {
          body = body.substring(startIndex);
        }
  
        // Remove everything from the endMarker onward, if present
        var endIndex = body.indexOf(endMarker);
        if (endIndex !== -1) {
          body = body.substring(0, endIndex);
        }
        // we should ignore Project gainers for now
        const subjectsToIgnore = ["New 52 Week Highs & Lows", "Percentage Gainers", "Percentage Losers", "Percentage Gainers & Losers", "Gaps Up", "New 52 Week Highs", "Largest Volume Change Increases", "Breakouts Up"]
        // Example loop context
        if (subjectsToIgnore.includes(subject)) {
          continue;  // Skip the rest of this loop iteration for ignored subjects
        }
       
        // Combine subject and cleaned body of the message
        var combinedText = "Subject: " + subject + "\n" +
                           "Body:\n" + body + "\n\n";
        Logger.log(combinedText);
        // filter out entries that contain New 52-Week highs and lows for NYSE
        // filter out entries that contain New 52-Week highs and lows for NASDAQ
        // If adding this message exceeds the chunk size, start a new chunk
        if (currentChunk.length + combinedText.length > maxChunkSize) {
          analyzeChunks.push(currentChunk);
          currentChunk = combinedText;
        } else {
          currentChunk += combinedText;
        }
      }
    }
  
    // Add any remaining content in the current chunk to the array
    if (currentChunk.length > 0) {
      analyzeChunks.push(currentChunk);
    }
  
    // Log the chunks for review
    // Logger.log(analyzeChunks);
    
    const owner = "FriendlyUser";
    const repo = "stock_agents";  // Replace with your repository name
    const url = `https://api.github.com/repos/${owner}/${repo}/dispatches`;
  
    // iterate through chunks and send it
    
    const payload = {
      event_type: "on-demand-test",
      client_payload: {
        Alerts: analyzeChunks
      }
    };
    
    const apiKey = scriptProperties.getProperty('trigger_pipeline')
    const options = {
      method: "post",
      contentType: "application/json",
      headers: {
        "Accept": "application/vnd.github+json",
        "Authorization": `Bearer ${apiKey}`,  // Replace with your GitHub token
        "X-GitHub-Api-Version": "2022-11-28"
      },
      muteHttpExceptions: true
    };
  
    for (var k = 0; k < analyzeChunks.length; k++) {
      const chunk = analyzeChunks[k];
      
      const payload = {
        event_type: "on-demand-test",
        client_payload: {
          Alerts: chunk
        }
      };
      
      // Update the payload for this iteration
      options.payload = JSON.stringify(payload);
      
      try {
        // const response = UrlFetchApp.fetch(url, options);
        Logger.log(`Chunk ${k + 1} - Status Code: ${response.getResponseCode()}`);
        Logger.log(`Chunk ${k + 1} - Response: ${response.getContentText()}`);
      } catch (error) {
        Logger.log(`Error triggering dispatch for chunk ${k + 1}: ${error}`);
      }
    }
  }
  
  
  
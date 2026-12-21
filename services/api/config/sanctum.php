<?php

return [

    /*
    |--------------------------------------------------------------------------
    | Token Expiration
    |--------------------------------------------------------------------------
    |
    | Sanctum API tokens expire after this many minutes. The default is
    | 7 days; set SANCTUM_EXPIRATION=null to let tokens live forever.
    | The rest of the Sanctum defaults come from the package config.
    |
    */

    'expiration' => env('SANCTUM_EXPIRATION', 10080),

];

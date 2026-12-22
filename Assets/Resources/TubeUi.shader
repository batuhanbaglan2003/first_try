// 0.71: arayüzü oyun görüntüsüyle aynı tüp camının içine sokar. Arayüz ayrı bir dokuya tam çözünürlükte çizilir (CrtEffect.uiCam),
// burada URP'nin mercek bozulmasıyla aynı formülle bükülür; kenarda renk kayması ve fosfor ışıması eklenir.
Shader "Hidden/DortTup/TubeUi"
{
    Properties { [PerRendererData] _MainTex ("Texture", 2D) = "black" {} }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Cull Off ZWrite Off ZTest Always
        Blend One OneMinusSrcAlpha // doku önceden çarpılmış alfa taşır
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            float4 _MainTex_TexelSize;
            float4 _LensA; // merkez xy, çarpan xy
            float4 _LensB; // theta, sigma, 1/ölçek, güç*100
            float4 _Pic;   // görüntünün ekrandaki yeri: x, y, en, boy (0-1)
            float _Split, _Glow;
            float _Flat;       // 1: bükme yok (TV kasasının paneli)
            float _Sat, _Gain; // doygunluk, parlaklık

            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; };
            v2f vert(appdata_base v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = v.texcoord.xy;
                return o;
            }

            // CrtEffect.LensUV ile aynı
            float2 Lens(float2 uv)
            {
                uv = (uv - 0.5) * _LensB.z + 0.5;
                float2 ruv = _LensA.zw * (uv - 0.5 - _LensA.xy);
                float ru = length(ruv);
                if (_LensB.w > 0.0) ru = tan(ru * _LensB.x) / (ru * _LensB.y + 1e-5);
                else ru = 1.0 / max(ru, 1e-5) * _LensB.x * atan(ru * _LensB.y);
                return uv + ruv * (ru - 1.0);
            }

            float4 frag(v2f i) : SV_Target
            {
                float2 p = _Flat > 0.5 ? i.uv : Lens((i.uv - _Pic.xy) / _Pic.zw);
                // Kenarda birkaç piksellik pay: görüntü camın kenarına arayüzden önce ulaşınca ince parlak çizgi kalıyordu
                if (any(p < -0.006) || any(p > 1.006)) return 0;
                p = saturate(p);
                float2 d = p - 0.5;
                float2 shift = d * dot(d, d) * _Split * 0.012 * _Pic.zw;
                float2 s = p * _Pic.zw + _Pic.xy;
                float4 c = tex2Dlod(_MainTex, float4(s, 0, 0));
                float4 r = tex2Dlod(_MainTex, float4(s - shift, 0, 0));
                float4 b = tex2Dlod(_MainTex, float4(s + shift, 0, 0));
                float4 o = float4(r.r, c.g, b.b, max(c.a, max(r.a, b.a)));

                // Işıma: iki halka örnek, yalnızca eklenir (arkasını karartmaz)
                float2 px = _MainTex_TexelSize.xy * (_MainTex_TexelSize.w / 360.0);
                float lod = log2(max(1.0, _MainTex_TexelSize.w / 360.0)) + 1.0; // küçültülmüş kopyadan okunur: ışıma lekesiz, yumuşak
                float3 g = 0;
                [unroll] for (int k = 0; k < 8; k++)
                {
                    float a = k * 0.7853982;
                    float2 dir = float2(cos(a), sin(a));
                    g += tex2Dlod(_MainTex, float4(s + dir * px * 1.5, 0, lod)).rgb * 0.07;
                    g += tex2Dlod(_MainTex, float4(s + dir * px * 4.0, 0, lod + 1.0)).rgb * 0.04;
                }
                // Geniş parlak alanın içinde (beyaz satır, can barı) ışıma yok: üstündeki koyu yazı ve ayrıntı solmasın. Koyu zemin de ışımaz.
                float around = dot(g, float3(0.299, 0.587, 0.114)) / 0.88;
                o.rgb += max(0.0, g - 0.04) * _Glow * (1.0 - smoothstep(0.2, 0.55, around));
                o.rgb = max(0.0, lerp(dot(o.rgb, float3(0.299, 0.587, 0.114)).xxx, o.rgb, _Sat)) * _Gain;
                return o;
            }
            ENDCG
        }
    }
}

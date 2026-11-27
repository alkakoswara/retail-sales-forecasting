from pathlib import Path
from datetime import date
import os
import pandas as pd
import streamlit as st
from cloud_data import read_bundle,number,SHOW,load
from cloud_data import load_verified,predict,CUTOFF
st.set_page_config(page_title='Demo prediksi penjualan',page_icon='📊',layout='wide')
HERE=Path(__file__).resolve().parent
fixture=False
base=HERE/'assets'
NAMES={'XGB_R02':'XGBoost','MA2':'Rata-rata 2 hari','Naive':'Nilai hari terakhir','actual':'Penjualan tercatat'}
st.title('Demo prediksi penjualan')
st.caption('Coba ramalan tujuh hari atau lihat hasil pengujian sebelumnya.')
if fixture:st.warning('DATA UJI SINTETIS. Angka, grafik, dan model pratinjau ini BUKAN hasil S14 aktual.')
st.info('Simulasi edukasi dengan data 2011. Bukan rekomendasi jumlah stok atau pembelian, dan belum terbukti cocok untuk bisnis Anda.')
@st.cache_data(show_spinner=False)
def data(path,synthetic):return read_bundle(path,expected_ids=2 if synthetic else 1497,fixture=synthetic)
@st.cache_resource(show_spinner=False)
def model_data(path,synthetic):return load_verified(path,fixture=synthetic)
try:
    with st.spinner('Memeriksa kelengkapan dan keutuhan hasil pengujian...'):result,records,qa=data(str(base),fixture)
except Exception as exc:
    st.error('Data belum lolos pemeriksaan. '+str(exc));st.info('Jangan mengubah data atau hash. Jalankan preflight dan laporkan pesan ini.');st.stop()
df=records
st.sidebar.header('Tentang jumlah unit')
st.sidebar.write('Unit dari transaksi yang lolos aturan data proyek. Bukan omzet, stok tersedia, seluruh penjualan setelah retur, atau permintaan sebenarnya.')
st.sidebar.caption('Nol menurut aturan data tidak selalu membuktikan tidak ada permintaan. Data yang hilang tidak diganti nol.')
st.sidebar.success('Hasil pengujian: pemeriksaan data lulus')
st.sidebar.caption('Model ramalan baru diperiksa terpisah saat tab digunakan. Jangan ubah sumber saat aplikasi berjalan. Setelah mengganti sumber, tutup lalu buka ulang aplikasi.')
tabs=st.tabs(['Ramalan baru','Ringkasan hasil','Hasil prediksi sebelumnya','Kelebihan dan keterbatasan'])
with tabs[0]:
    st.subheader('Coba ramalan tujuh hari')
    st.write('Masukkan jumlah unit pada satu hari. Model menghitung perkiraan untuk tujuh hari setelahnya, bukan mengambil prediksi tersimpan.')
    st.caption('Model XGBoost tersimpan • Batas data model: 30 November 2011 • Tidak dilatih ulang saat Anda menekan tombol')
    st.warning('Tanggal hanya memberi label hari hasil, tidak memperbarui model. Model hanya memakai jumlah unit pada tanggal acuan dan jarak hari. Nilai unit yang sama menghasilkan ramalan sama untuk ID mana pun; model tidak membaca pola seluruh riwayat.')
    with st.form('new_forecast'):
        origin=st.date_input('Tanggal acuan (akhir hari)',value=date(2011,11,30),min_value=date(2011,11,30),max_value=date(2100,12,24),help='Isi tanggal saat jumlah unit sudah diketahui. Perkiraan dimulai pada hari berikutnya.')
        units=st.number_input('Jumlah unit pada tanggal acuan',min_value=0.0,value=None,step=1.0,placeholder='Isi jumlah unit, misalnya 12',help='Sesuai aturan data proyek, bukan omzet atau stok. Desimal diperbolehkan. Data belum diketahui bukan nol.')
        submitted=st.form_submit_button('Hitung ramalan 7 hari',type='primary')
    if submitted:
        st.session_state.pop('forecast',None)
        if units is None:st.error('Isi jumlah unit terlebih dahulu. Jangan isi nol untuk menggantikan data yang belum diketahui.')
        else:
            try:
                with st.spinner('Memeriksa model dan menghitung ramalan...'):
                    model,proof=model_data(str(base),fixture)
                    st.session_state['forecast']=(predict(model,origin,units),proof,str(origin),float(units))
            except Exception as exc:st.error('Ramalan belum dapat dibuat: '+str(exc));st.info('Hentikan dan laporkan pesan ini. Jangan mengubah hash atau memasang paket otomatis.')
    if 'forecast' in st.session_state:
        rows,proof,used_date,used_units=st.session_state['forecast']
        st.subheader('Hasil ramalan')
        if fixture:st.warning('HASIL MODEL SINTETIS, bukan model atau ramalan S14 aktual.')
        st.caption(f'Hasil untuk masukan yang dikirim: {used_date}, {used_units:g} unit. Setelah mengubah form, tekan Hitung lagi untuk memperbarui hasil.')
        out=pd.DataFrame(rows);out['Tanggal']=pd.to_datetime(out['Tanggal'])
        st.line_chart(out.set_index('Tanggal')[['Perkiraan unit']])
        st.dataframe(out.assign(Tanggal=out.Tanggal.dt.strftime('%d-%m-%Y')),hide_index=True,width='stretch')
        st.caption('Ini perkiraan, bukan jumlah pasti. Data pembanding masa depan belum tersedia; tidak ada angka akurasi untuk masukan ini. Nilai tidak dipotong atau dibulatkan menjadi stok.')
        if (out['Perkiraan unit']<0).any():st.warning('Model menghasilkan nilai negatif. Nilai ini tidak dapat ditafsirkan sebagai jumlah penjualan; jangan gunakan langsung untuk planning.')
        with st.expander('Detail model dan pemeriksaan'):st.json(proof)
with tabs[1]:
    st.subheader('Seberapa dekat prediksi dengan penjualan tercatat?')
    st.write('Pengujian: 1 September sampai 7 Desember 2011. Bagian ini menampilkan hasil yang sudah tersimpan, bukan membuat ramalan baru.')
    a,b,c=st.columns(3);a.metric('Prediksi dijadwalkan',f"{qa['scheduled']:,}");b.metric('Bisa dibandingkan',f"{qa['eligible']:,}");c.metric('Data untuk penilaian',f"{100*qa['eligible']/qa['scheduled']:.2f}%")
    if not fixture:st.write('Kesalahan rata-rata XGBoost lebih kecil daripada cara yang memakai nilai hari terakhir. Namun, rata-rata dua hari masih lebih baik pada ukuran ini. Manfaat model tidak merata untuk semua ID.')
    rows=[{'Metode':NAMES[n],'Rata-rata selisih (unit)':number(result['metrics'][n]['MAE_exact'])} for n in SHOW]
    st.dataframe(pd.DataFrame(rows),hide_index=True,width='stretch')
    st.caption('Selisih berarti besarnya kesalahan tanpa memperhatikan arahnya. Lebih kecil lebih baik; bukan persen akurasi.')
    with st.expander('Detail pengujian'):
        st.write('XGB_R02 dipilih pada validasi, bukan dipilih ulang berdasarkan hasil uji akhir. Semua metode utama dibandingkan pada data yang sama. Metrik dibaca dari results.json beku.')
        detail=[dict(Model=n,MAE=number(result['metrics'][n]['MAE_exact']),RMSE=result['metrics'][n]['RMSE'],MASE=number(result['metrics'][n]['MASE_exact']),N=result['metrics'][n]['N_scored']) for n in SHOW]
        st.dataframe(pd.DataFrame(detail),hide_index=True,width='stretch');st.caption('MAE/RMSE dalam unit target proyek. MASE bukan persen akurasi. Snapshot model berbeda antar tanggal uji karena S14 melatih ulang secara berkala; skor ini bukan validasi model fixedsnapshot untuk semua tanggal baru.')
with tabs[2]:
    st.subheader('Lihat hasil prediksi sebelumnya')
    st.write('Pilih titik awal dan ID untuk melihat hasil tujuh hari berikutnya. Ini hasil lama yang sudah tersimpan.')
    l,r=st.columns(2);o=l.selectbox('Tanggal acuan (akhir hari)',sorted(df.origin.unique()));cid=r.selectbox('ID dalam data',sorted(df.code_id.unique()),help='Penanda analisis, bukan nama produk yang sudah diverifikasi.')
    view=df[(df.origin==o)&(df.code_id==cid)].sort_values('horizon').copy()
    chart=view.set_index('day')[['actual']+SHOW].rename(columns=NAMES);chart.index=pd.to_datetime(chart.index)
    long=chart.reset_index().melt(id_vars='day',var_name='Metode',value_name='Unit')
    st.vega_lite_chart(long,{'mark':{'type':'line','point':True,'invalid':'break-paths-show-domains'},'encoding':{'x':{'field':'day','type':'temporal','title':'Tanggal'},'y':{'field':'Unit','type':'quantitative','title':'Jumlah unit menurut aturan data'},'color':{'field':'Metode','type':'nominal'},'tooltip':[{'field':'day','type':'temporal'},{'field':'Metode'},{'field':'Unit','format':'.3f'}]}},width='stretch')
    st.caption('Garis terputus berarti data pembanding tidak tersedia, bukan penjualan nol. Prediksi pada tanggal itu tetap bisa terlihat, tetapi kesalahannya tidak dinilai.')
    with st.expander('Lihat angka per hari'):
        table=view[['day','horizon','actual']+SHOW].rename(columns={'day':'Tanggal','horizon':'Hari ke',**NAMES})
        table['Penilaian']=view.eligible.map({True:'Dapat dinilai',False:'Data tidak tersedia'})
        for n in SHOW:table['Selisih '+NAMES[n]]=(view[n]-view.actual).abs().where(view.eligible)
        st.dataframe(table,hide_index=True,width='stretch');st.caption('Sel kosong berarti tidak tersedia/tidak dinilai. Selisih di sini hanya untuk baris tampilan, bukan menghitung ulang skor pengujian.')
with tabs[3]:
    st.subheader('Pahami manfaat dan batas model')
    choice=st.selectbox('Lihat satu analisis',['Selisih menurut jarak hari','Selisih menurut tanggal acuan','Berapa banyak ID yang terbantu?'])
    if choice!='Berapa banyak ID yang terbantu?':
        key='horizon' if choice=='Selisih menurut jarak hari' else 'origin';rows=[]
        for label,item in result['breakdown'][key].items():
            row={'Bagian':('Hari ke-'+label) if key=='horizon' else label,'Jumlah dinilai':item['eligible_E']}
            for n in SHOW:row[NAMES[n]]=number(item['rows'][n]['MAE_exact'])
            rows.append(row)
        chart=pd.DataFrame(rows).set_index('Bagian');st.bar_chart(chart[list(NAMES[n] for n in SHOW)],stack=False)
        st.caption('Rata-rata selisih dalam unit. Hari ke-3 tidak memiliki data pembanding untuk penilaian; bukan berarti prediksi tanpa kesalahan.')
        with st.expander('Lihat angka analisis'):st.dataframe(chart,width='stretch')
    else:
        d=result['paired']['Naive']['comparisons']['XGB_R02']['identity_win_loss_tie']
        st.bar_chart(pd.DataFrame({'Jumlah ID':{'XGBoost lebih dekat':d.get('win',0),'Cara hari terakhir lebih dekat':d.get('loss',0),'Sama':d.get('tie',0)}}));st.caption('Dibandingkan dengan metode nilai hari terakhir pada data yang sama. Kesalahan keseluruhan lebih kecil tidak berarti sebagian besar ID terbantu.')
    st.write('Model tidak mengetahui stok, waktu pengiriman, atau biaya bisnis. Hasil bukan rekomendasi jumlah pembelian dan bukan bukti peningkatan keuntungan. Data kosong bukan bukti toko tutup.')
    with st.expander('Catatan teknis tambahan'):
        st.write('Seasonal7 dan MA3 hanya tersedia sebagian, sehingga tidak masuk tabel perbandingan utama. Perubahan skor validasi ke uji akhir saja tidak membuktikan overfit. Demo tidak membaca XLSX mentah dan tidak melakukan training/tuning/scoring ulang. Notebook reproduksi adalah bagian terpisah.')

st.caption('Data: Chen (2012), Online Retail II, UCI Machine Learning Repository. CC BY 4.0. Diolah dengan filter transaksi, agregasi harian, aturan nol/NA, cohort, dan evaluasi temporal proyek. Tidak menampilkan data pelanggan atau invoice.')
st.markdown('[Sumber dan atribusi](https://archive.ics.uci.edu/dataset/502/online+retail+ii) · [Lisensi data CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode)')
